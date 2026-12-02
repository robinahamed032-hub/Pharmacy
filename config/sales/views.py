import json
import uuid
from datetime import timedelta
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import Sum, Q
from .models import Sale, SaleItem
from inventory.models import Medicine
from customers.models import Customer
from django.contrib.auth.models import User
from django.db.models import Count


@login_required
def dashboard(request):
    today = timezone.now().date()
    low_stock_medicines = Medicine.objects.filter(stock_quantity__lte=10)
    expiring_soon = Medicine.objects.filter(expiry_date__lte=today + timedelta(days=30), stock_quantity__gt=0)

    total_medicines = Medicine.objects.count()
    today_sales = Sale.objects.filter(created_at__date=today).aggregate(total=Sum('grand_total'))['total'] or 0
    total_due = Sale.objects.aggregate(total=Sum('due_amount'))['total'] or 0

    # Last 7 Days Sales Chart Data
    last_7_days = [today - timedelta(days=i) for i in range(6, -1, -1)]
    chart_labels = [d.strftime('%d %b') for d in last_7_days]
    chart_sales_data = []

    for d in last_7_days:
        day_total = Sale.objects.filter(created_at__date=d).aggregate(total=Sum('grand_total'))['total'] or 0
        chart_sales_data.append(float(day_total))

    return render(request, 'sales/dashboard.html', {
        'total_medicines': total_medicines,
        'today_sales': today_sales,
        'total_due': total_due,
        'low_stock_medicines': low_stock_medicines,
        'expiring_soon': expiring_soon,
        'chart_labels': json.dumps(chart_labels),
        'chart_sales_data': json.dumps(chart_sales_data),
    })


@login_required
def pos_billing(request):
    cart = request.session.get('cart', {})
    medicines = Medicine.objects.filter(stock_quantity__gt=0).order_by('name')
    all_medicines = Medicine.objects.all().order_by('name')
    customers = Customer.objects.all().order_by('name')


    medicines_data = [
        {
            'id': m.id,
            'name': m.name,
            'generic': m.generic_name or '',
            'price': float(m.selling_price),
            'stock': m.stock_quantity,
        }
        for m in all_medicines
    ]

    # Alternative Generic Suggestion Logic
    search_query = request.GET.get('q', '').strip()
    out_of_stock_med = None
    alternative_medicines = []

    if search_query:
        searched_med = Medicine.objects.filter(name__icontains=search_query).first()
        if searched_med and searched_med.stock_quantity == 0:
            out_of_stock_med = searched_med
            alternative_medicines = Medicine.objects.filter(
                generic_name__iexact=searched_med.generic_name,
                stock_quantity__gt=0
            ).exclude(id=searched_med.id)

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add_to_cart':
            med_id = str(request.POST.get('medicine_id'))
            qty = int(request.POST.get('quantity', 1))
            medicine = get_object_or_404(Medicine, id=med_id)

            current_qty = cart.get(med_id, {}).get('quantity', 0)
            if current_qty + qty > medicine.stock_quantity:
                messages.error(request, f'Only {medicine.stock_quantity} pcs of {medicine.name} available in stock!')
            else:
                cart[med_id] = {
                    'name': medicine.name,
                    'price': float(medicine.selling_price),
                    'quantity': current_qty + qty,
                }
                request.session['cart'] = cart
            return redirect('pos_billing')

        elif action == 'update_qty':
            med_id = str(request.POST.get('medicine_id'))
            if med_id in cart:
                medicine = get_object_or_404(Medicine, id=med_id)
                op = request.POST.get('op')
                current_qty = cart[med_id]['quantity']

                if op == 'inc':
                    new_qty = current_qty + 1
                elif op == 'dec':
                    new_qty = current_qty - 1
                else:
                    new_qty = int(request.POST.get('quantity', current_qty) or 1)

                if new_qty <= 0:
                    del cart[med_id]
                elif new_qty > medicine.stock_quantity:
                    messages.error(request, f'Only {medicine.stock_quantity} pcs of {medicine.name} available in stock!')
                else:
                    cart[med_id]['quantity'] = new_qty

                request.session['cart'] = cart
            return redirect('pos_billing')

        elif action == 'remove_item':
            med_id = str(request.POST.get('medicine_id'))
            if med_id in cart:
                del cart[med_id]
                request.session['cart'] = cart
            return redirect('pos_billing')

        elif action == 'checkout':
            if not cart:
                messages.error(request, 'Cart is empty!')
                return redirect('pos_billing')

            customer_id = request.POST.get('customer_id') or None
            discount = Decimal(request.POST.get('discount', 0) or 0)
            vat = Decimal(request.POST.get('vat', 0) or 0)
            paid_amount = Decimal(request.POST.get('paid_amount', 0) or 0)

            subtotal = sum(Decimal(str(item['price'])) * item['quantity'] for item in cart.values())
            grand_total = (subtotal - discount) + vat
            due_amount = max(Decimal('0.00'), grand_total - paid_amount)

            user_branch = request.user.profile.branch if hasattr(request.user, 'profile') else None

            sale = Sale.objects.create(
                invoice_no=f"INV-{uuid.uuid4().hex[:6].upper()}",
                branch=user_branch,
                customer=Customer.objects.filter(id=customer_id).first() if customer_id else None,
                salesman=request.user,
                subtotal=subtotal,
                discount=discount,
                vat=vat,
                grand_total=grand_total,
                paid_amount=paid_amount,
                due_amount=due_amount,
            )

            for med_id, item in cart.items():
                med = get_object_or_404(Medicine, id=med_id)
                SaleItem.objects.create(
                    sale=sale,
                    medicine=med,
                    quantity=item['quantity'],
                    unit_price=Decimal(str(item['price'])),
                    total_price=Decimal(str(item['price'])) * item['quantity'],
                )
                med.stock_quantity -= item['quantity']
                med.save()

            request.session['cart'] = {}
            messages.success(request, f'Invoice {sale.invoice_no} created successfully!')
            return redirect('invoice_detail', invoice_no=sale.invoice_no)

    cart_items = []
    subtotal = Decimal('0.00')
    for med_id, item in cart.items():
        total = Decimal(str(item['price'])) * item['quantity']
        subtotal += total
        cart_items.append({
            'id': med_id,
            'name': item['name'],
            'price': item['price'],
            'quantity': item['quantity'],
            'total': total,
        })

    return render(request, 'sales/pos_billing.html', {
        'medicines': medicines,
        'medicines_json': json.dumps(medicines_data),
        'customers': customers,
        'cart_items': cart_items,
        'subtotal': subtotal,
        'out_of_stock_med': out_of_stock_med,
        'alternative_medicines': alternative_medicines,
    })


@login_required
def sale_list(request):
    query = request.GET.get('q', '').strip()
    sales = Sale.objects.select_related('customer', 'salesman', 'branch').all().order_by('-created_at')

    if query:
        sales = sales.filter(
            Q(invoice_no__icontains=query) |
            Q(customer__phone__icontains=query) |
            Q(customer__name__icontains=query)
        )

    return render(request, 'sales/sale_list.html', {
        'sales': sales,
        'query': query,
    })


@login_required
def invoice_detail(request, invoice_no):
    if str(invoice_no).isdigit():
        sale = get_object_or_404(Sale, id=int(invoice_no))
    else:
        sale = get_object_or_404(Sale, invoice_no=invoice_no)
    return render(request, 'sales/invoice_detail.html', {'sale': sale})


@login_required
def sale_return(request, sale_id):
    sale = get_object_or_404(Sale, id=sale_id)
    if request.method == 'POST':
        total_return_amount = Decimal('0.00')
        any_returned = False

        for item in sale.items.all():
            return_qty = int(request.POST.get(f'return_qty_{item.id}', 0) or 0)
            max_returnable = item.quantity - item.returned_quantity

            if 0 < return_qty <= max_returnable:
                any_returned = True
                item.returned_quantity += return_qty
                item.save()


                if item.medicine:
                    item.medicine.stock_quantity += return_qty
                    item.medicine.save()


                total_return_amount += (item.unit_price * return_qty)

        if any_returned:

            sale.subtotal = max(Decimal('0.00'), sale.subtotal - total_return_amount)
            sale.grand_total = max(Decimal('0.00'), sale.grand_total - total_return_amount)


            if sale.due_amount >= total_return_amount:
                sale.due_amount -= total_return_amount
                refund_cash = Decimal('0.00')
            else:
                refund_cash = total_return_amount - sale.due_amount
                sale.due_amount = Decimal('0.00')
                sale.paid_amount = max(Decimal('0.00'), sale.paid_amount - refund_cash)

            sale.save()

            if refund_cash > 0:
                messages.warning(
                    request,
                    f'Return processed! Stock restored. Please refund {refund_cash:.2f} BDT cash to customer.'
                )
            else:
                messages.success(
                    request,
                    f'Return processed! Stock restored and {total_return_amount:.2f} BDT adjusted from customer due.'
                )
        else:
            messages.info(request, 'No valid return quantity was entered.')

        return redirect('invoice_detail', invoice_no=sale.invoice_no)

    return render(request, 'sales/sale_return.html', {'sale': sale})
@login_required
def salesman_report(request):
    salesmen = User.objects.all()
    selected_salesman_id = request.GET.get('salesman', '')
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')

    sales_qs = Sale.objects.select_related('salesman', 'customer').prefetch_related('items__medicine').order_by('-created_at')

    if selected_salesman_id:
        sales_qs = sales_qs.filter(salesman_id=selected_salesman_id)
    if date_from:
        sales_qs = sales_qs.filter(created_at__date__gte=date_from)
    if date_to:
        sales_qs = sales_qs.filter(created_at__date__lte=date_to)

    summary_data = []
    for sm in salesmen:
        sm_sales = Sale.objects.filter(salesman=sm)
        if date_from:
            sm_sales = sm_sales.filter(created_at__date__gte=date_from)
        if date_to:
            sm_sales = sm_sales.filter(created_at__date__lte=date_to)

        agg = sm_sales.aggregate(
            total_invoices=Count('id'),
            total_amount=Sum('grand_total'),
            total_paid=Sum('paid_amount'),
            total_due=Sum('due_amount'),
        )
        if agg['total_invoices'] > 0:
            role_label = sm.profile.get_role_display() if hasattr(sm, 'profile') else 'Staff'
            summary_data.append({
                'user': sm,
                'role': role_label,
                'invoices': agg['total_invoices'],
                'total_amount': agg['total_amount'] or 0,
                'total_paid': agg['total_paid'] or 0,
                'total_due': agg['total_due'] or 0,
            })

    return render(request, 'sales/salesman_report.html', {
        'salesmen': salesmen,
        'summary_data': summary_data,
        'sales': sales_qs,
        'selected_salesman_id': selected_salesman_id,
        'date_from': date_from,
        'date_to': date_to,
    })