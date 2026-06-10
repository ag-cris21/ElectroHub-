from django.shortcuts import render


def hello(request):
    return render(request, 'index.html')


def about(request):
    return render(request, 'index.html')
 
def inicio(request):
    return render(request, "pages/inicio.html")