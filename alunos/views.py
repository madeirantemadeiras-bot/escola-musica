from django.shortcuts import render
from .models import Aluno


def lista_alunos(request):

    alunos = Aluno.objects.all().order_by('nome')

    context = {
        'alunos': alunos
    }

    return render(
        request,
        'alunos/lista.html',
        context
    )