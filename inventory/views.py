from decimal import Decimal
from django.contrib import messages
from django.db.models import F, Q
from django.shortcuts import redirect, render
from .models import Category, Product, StockMovement



def product_list(request):
    products = Product.objects.select_related('category')
    categories = Category.objects.all()

    q = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '')
    low_only = request.GET.get('low_stock')

    if q:
        products = products.filter(Q(name__icontains=q) | Q(sku__icontains=q))

    if category_id:
        products = products.filter(category_id=category_id)

    if low_only:
        products = products.filter(current_stock__lte=F('reorder_level'))

    data = {
        'products': products,
        'categories': categories,
        'q': q,
        'selected_category': category_id,
        'low_only': low_only,
    }
    return render(request, 'inventory/product_list.html', data)


def product_add(request):
    categories = Category.objects.all()

    if request.method == 'POST':
        sku = request.POST.get('sku', '').strip()
        name = request.POST.get('name', '').strip()
        category_id = request.POST.get('category', '')
        unit_price = Decimal(request.POST.get('unit_price', '0'))
        reorder_level = int(request.POST.get('reorder_level', '5'))
        current_stock = int(request.POST.get('current_stock', '0'))

        if not sku or not name or not category_id:
            messages.error(request, 'SKU, Name, and Category are required.')
            return render(request, 'inventory/product_form.html', {'categories': categories})

        if Product.objects.filter(sku=sku).exists():
            messages.error(request, 'A product with this SKU already exists.')
            return render(request, 'inventory/product_form.html', {'categories': categories})

        if unit_price <= 0:
            messages.error(request, 'Unit price must be greater than 0.')
            return render(request, 'inventory/product_form.html', {'categories': categories})

        category = Category.objects.get(id=category_id)

        Product.objects.create(
            sku=sku,
            name=name,
            category=category,
            unit_price=unit_price,
            reorder_level=reorder_level,
            current_stock=current_stock,
        )
        messages.success(request, 'Product added successfully.')
        return redirect('product_list')

    return render(request, 'inventory/product_form.html', {'categories': categories})


def movement_list(request):
    movements = StockMovement.objects.select_related('product').order_by('-created_at')
    mtype = request.GET.get('type', 'ALL')

    if mtype in ('IN', 'OUT'):
        movements = movements.filter(movement_type=mtype)
    else:
        mtype = 'ALL'

    data = {
        'movements': movements,
        'mtype': mtype,
    }
    return render(request, 'inventory/movement_list.html', data)

def details(request, id):
    product = Product.objects.get(id=id)
    return render(request, 'inventory/product_detail.html', {'product': product})




def delete_product(request, id):
    product = Product.objects.get(id=id)
    product.delete()
    messages.success(request, 'The product deleted successfully')
    return redirect('product_list')
def update_product(request, id):
    product = Product.objects.get(id=id)
    categories = Category.objects.all()

    if request.method == 'POST':
        product.sku = request.POST.get('sku', '')
        product.name = request.POST.get('name', '')
        product.category = Category.objects.get(id=request.POST.get('category'))
        product.unit_price = Decimal(request.POST.get('unit_price', '0'))
        product.reorder_level = int(request.POST.get('reorder_level', '5'))
        product.current_stock = int(request.POST.get('current_stock', '0'))
        product.save()

        messages.success(request, 'Product updated successfully.')
        return redirect('product_details', id=product.id)

    return render(request, 'inventory/update_product.html', {
        'product': product,
        'categories': categories,
    })