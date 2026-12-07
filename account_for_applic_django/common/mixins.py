class DataMixin:

    title: str = ''
    default_paginate_by: int = 10

    count_context_name: str = ''
    keep_query_params = False

    def get_paginate_by(self, queryset):
        paginate_by = getattr(self, 'paginate_by', None)

        if paginate_by is None:
            return self.default_paginate_by

        return paginate_by

    def get_additional_context(self):
        return {}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['title'] = self.title

        context.update(
            self.get_additional_context()
        )

        if self.count_context_name and context.get('paginator'):
            context[self.count_context_name] = (
                context['paginator'].count
            )

        if self.keep_query_params:
            query_params = self.request.GET.copy()
            query_params.pop('page', None)

            context['pagination_query'] = query_params.urlencode()

        return context
