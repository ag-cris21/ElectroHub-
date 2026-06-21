from django.shortcuts import render
from .scraper import buscar_en_todas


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
