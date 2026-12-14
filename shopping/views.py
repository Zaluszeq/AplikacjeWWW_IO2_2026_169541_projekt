from django.shortcuts import render
from .models import ShoppingList


def shopping_list(request):
    shopping_lists = ShoppingList.objects.all()
    return render(request, 'shopping/shopping_list.html', {'shopping_lists': shopping_lists})