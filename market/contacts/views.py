from django.shortcuts import render

def contacts(request):
    data = {
        'title': 'Контакти',
    }
    return render(request, 'contacts/contacts.html', data)

# Create your views here.
