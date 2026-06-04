from django.shortcuts import render

def about(request):
    data = {
        'title': 'Про нас',
    }
    return render(request, 'about/about.html', data)