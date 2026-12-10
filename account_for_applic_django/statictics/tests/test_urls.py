from django.urls import reverse, resolve


def test_statistics_list_url():
    url = reverse('statictics:list')

    match = resolve(url)

    assert match.view_name == 'statictics:list'
    assert match.kwargs == {}
