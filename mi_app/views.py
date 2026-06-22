from django.shortcuts import render
from .scraper import buscar_en_todas, _buscar_ardunel


def inicio(request):
    return render(request, "pages/inicio.html")


def buscarProducto(request):
    query = request.GET.get('q', '').strip()

    resultados = {'ardunel': [], 'epy': [], 'sawers': []}
    if query:
        resultados = buscar_en_todas(query)

    context = {
        'query': query,
        'ardunel': resultados['ardunel'],
        'epy': resultados['epy'],
        'sawers': resultados['sawers'],
    }
    return render(request, 'pages/busqueda.html', context)


def buscarArduNel(request):
    query = request.GET.get('q', '').strip()
    resultados = _buscar_ardunel(query) if query else []
    context = {
        'query': query,
        'resultados': resultados,
    }
    return render(request, 'pages/ardunel.html', context)
