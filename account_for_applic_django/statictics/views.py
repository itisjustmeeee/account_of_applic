from django.db.models import (
    Avg,
    Count,
    Max,
    Min,
    Q,
)
from django.shortcuts import render
from user_requests.models import UserRequest
from django.core.paginator import Paginator

from django.contrib.auth import get_user_model

User = get_user_model()


def statictics(request):
    requests_queryset = UserRequest.objects.all()

    total_stats = requests_queryset.aggregate(
        total_requests=Count('id'),
        average_priority=Avg('priority_number'),
        max_priority=Max('priority_number'),
        min_priority=Min('priority_number'),
        answered_requests=Count(
            'id',
            filter=Q(answer_record__isnull=False),
        ),
        unanswered_requests=Count(
            'id',
            filter=Q(answer_record__isnull=True)
        ),
    )

    categories_stats = (
        UserRequest.objects
        .values(
            'category__name',
        )
        .annotate(
            request_count=Count('id'),
        )
        .order_by('-request_count', 'category__name')
    )

    statuses_stats = (
        UserRequest.objects
        .values(
            'status__name',
        )
        .annotate(
            request_count=Count('id'),
        )
        .order_by('-request_count', 'status__name')
    )

    users_stats = (
        User.objects
        .annotate(
            requests_count=Count(
                'requests',
            ),
        )
        .filter(
            requests_count__gt=0,
        )
        .order_by(
            '-requests_count',
            'username',
        )
    )

    paginator = Paginator(requests_queryset, 10)

    page_obj = paginator.get_page(request.GET.get('page'))

    query_params = request.GET.copy()
    query_params.pop('page', None)

    pagination_query = query_params.urlencode()

    context = {
        'total_stats': total_stats,
        'categories_stats': categories_stats,
        'statuses_stats': statuses_stats,
        'users_stats': users_stats,
        'page_obj': page_obj,
        'pagination_query': pagination_query,
        'is_paginated': page_obj.has_other_pages(),
    }

    return render(
        request,
        'statictics/statictics.html',
        context,
    )
