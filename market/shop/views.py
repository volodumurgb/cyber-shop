from django.shortcuts import render

def home(request):
    data = {
        'title': 'Головна сторінка',
    }
    return render(request, 'shop/index.html', data)