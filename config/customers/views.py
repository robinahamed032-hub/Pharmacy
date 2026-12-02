from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Customer
from sales.models import Sale
from accounts.views import is_admin

@login_required
def customer_list(request):
    query = request.GET.get('q', '').strip()
    customers = Customer.objects.all().order_by('-id')
    selected_customer = None
    customer_sales = []

    if query:
        customers = customers.filter(Q(phone__icontains=query) | Q(id__icontains=query) | Q(name__icontains=query))
        if customers.count() == 1:
            selected_customer = customers.first()
            customer_sales = Sale.objects.filter(customer=selected_customer).order_by('-created_at')

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'create':
            Customer.objects.get_or_create(
                phone=request.POST.get('phone'),
                defaults={'name': request.POST.get('name'), 'address': request.POST.get('address')}
            )
            messages.success(request, 'Customer saved.')
            return redirect('customer_list')
        elif action == 'pay_due':
            cust = get_object_or_404(Customer, id=request.POST.get('customer_id'))
            pay = Decimal(request.POST.get('pay_due') or 0)
            if pay > 0:
                cust.total_due = max(Decimal('0.00'), cust.total_due - pay)
                cust.save()
                messages.success(request, f'Received ${pay} from {cust.name}.')
            return redirect(f'/customers/?q={cust.phone}')

    return render(request, 'customers/customer_list.html', {
        'customers': customers,
        'selected_customer': selected_customer,
        'customer_sales': customer_sales,
        'query': query,
        'is_admin': is_admin(request.user)
    })

@login_required
def customer_edit(request, pk):
    cust = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        cust.name = request.POST.get('name')
        cust.phone = request.POST.get('phone')
        cust.address = request.POST.get('address')
        cust.total_due = Decimal(request.POST.get('total_due') or 0)
        cust.save()
        messages.success(request, 'Customer updated.')
        return redirect('customer_list')
    return render(request, 'customers/customer_edit.html', {'customer': cust, 'is_admin': is_admin(request.user)})

@login_required
def customer_delete(request, pk):
    get_object_or_404(Customer, pk=pk).delete()
    messages.success(request, 'Customer deleted.')
    return redirect('customer_list')