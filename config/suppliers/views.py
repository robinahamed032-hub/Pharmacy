from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from .models import Supplier


@login_required
def supplier_list(request):
    query = request.GET.get('q', '').strip()
    suppliers = Supplier.objects.all().order_by('id')

    if query:
        suppliers = suppliers.filter(
            Q(company_name__icontains=query) |
            Q(name__icontains=query) |
            Q(phone__icontains=query)
        )

    if request.method == 'POST':
        company_name = request.POST.get('company_name', '').strip()
        name = request.POST.get('name', '').strip()
        phone = request.POST.get('phone', '').strip()
        address = request.POST.get('address', '').strip()
        due_val = request.POST.get('due_amount', 0) or 0

        supplier = Supplier(
            company_name=company_name,
            name=name,
            phone=phone,
            address=address
        )
        if hasattr(Supplier, 'due_amount'):
            supplier.due_amount = Decimal(str(due_val))
        supplier.save()

        messages.success(request, 'New supplier added successfully!')
        return redirect('supplier_list')

    return render(request, 'suppliers/supplier_list.html', {
        'suppliers': suppliers,
        'query': query,
    })


@login_required
def supplier_edit(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)
    if request.method == 'POST':
        supplier.company_name = request.POST.get('company_name', '').strip()
        supplier.name = request.POST.get('name', '').strip()
        supplier.phone = request.POST.get('phone', '').strip()
        supplier.address = request.POST.get('address', '').strip()
        due_val = request.POST.get('due_amount', 0) or 0

        if hasattr(supplier, 'due_amount'):
            supplier.due_amount = Decimal(str(due_val))
        supplier.save()

        messages.success(request, 'Supplier updated successfully!')
        return redirect('supplier_list')

    suppliers = Supplier.objects.all().order_by('id')
    return render(request, 'suppliers/supplier_list.html', {
        'suppliers': suppliers,
        'edit_supplier': supplier,
        'query': '',
    })


@login_required
def supplier_delete(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)
    supplier.delete()
    messages.success(request, 'Supplier deleted successfully!')
    return redirect('supplier_list')