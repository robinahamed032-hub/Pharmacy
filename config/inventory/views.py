import csv
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Medicine, StockTransfer
from accounts.models import Branch, Profile
from suppliers.models import Supplier


def get_user_branch_and_role(user):
    profile = Profile.objects.filter(user=user).first()
    if not profile:
        role = 'ADMIN' if user.is_superuser else 'SALESMAN'
        profile = Profile.objects.create(user=user, role=role)

    # প্রোফাইলে নির্দিষ্ট ব্রাঞ্চ সেট থাকলে এবং রোল ADMIN না হলে সে শুধু ওই ব্রাঞ্চের ডেটাই দেখবে
    if profile.branch and profile.role != 'ADMIN':
        is_admin = False
        user_branch = profile.branch
    elif profile.role == 'ADMIN' or user.is_superuser:
        is_admin = True
        user_branch = profile.branch
    else:
        is_admin = False
        user_branch = None

    return is_admin, user_branch


def is_user_manager(user):
    profile = Profile.objects.filter(user=user).first()
    return bool(profile and profile.role == 'MANAGER')


def execute_stock_move(source_med, to_branch, quantity):
    source_med.stock_quantity -= quantity
    source_med.save()

    dest_med, created = Medicine.objects.get_or_create(
        branch=to_branch,
        name=source_med.name,
        generic_name=source_med.generic_name,
        defaults={
            'supplier': source_med.supplier,
            'batch_no': source_med.batch_no,
            'barcode': source_med.barcode,
            'purchase_price': source_med.purchase_price,
            'selling_price': source_med.selling_price,
            'stock_quantity': 0,
            'expiry_date': source_med.expiry_date,
        }
    )
    dest_med.stock_quantity += quantity
    dest_med.save()


@login_required
def medicine_list(request):
    is_admin, user_branch = get_user_branch_and_role(request.user)
    selected_branch_id = request.GET.get('branch', '')

    medicines = Medicine.objects.select_related('branch', 'supplier').all().order_by('-id')

    if is_admin:
        if selected_branch_id:
            medicines = medicines.filter(branch_id=selected_branch_id)
    else:
        if user_branch:
            medicines = medicines.filter(branch=user_branch)
        else:
            medicines = Medicine.objects.none()

    suppliers = Supplier.objects.all().order_by('company_name')
    branches = Branch.objects.all()

    return render(request, 'inventory/medicine_list.html', {
        'medicines': medicines,
        'suppliers': suppliers,
        'branches': branches,
        'is_admin': is_admin,
        'user_branch': user_branch,
        'selected_branch_id': selected_branch_id,
    })


@login_required
def medicine_create(request):
    if request.method == 'POST':
        is_admin, user_branch = get_user_branch_and_role(request.user)

        if is_admin:
            branch_id = request.POST.get('branch')
            branch_obj = Branch.objects.filter(id=branch_id).first() if branch_id else Branch.objects.first()
        else:
            branch_obj = user_branch

        if not branch_obj:
            messages.error(request, 'Your account has no branch assigned! Contact Admin.')
            return redirect('medicine_list')

        supplier_id = request.POST.get('supplier')
        supplier_obj = Supplier.objects.filter(id=supplier_id).first() if supplier_id else None

        Medicine.objects.create(
            branch=branch_obj,
            supplier=supplier_obj,
            name=request.POST.get('name'),
            generic_name=request.POST.get('generic_name'),
            batch_no=request.POST.get('batch_no') or 'BATCH-001',
            barcode=request.POST.get('barcode') or '',
            purchase_price=request.POST.get('purchase_price') or 0,
            selling_price=request.POST.get('selling_price') or 0,
            stock_quantity=request.POST.get('stock_quantity') or 0,
            damaged_quantity=request.POST.get('damaged_quantity') or 0,
            expiry_date=request.POST.get('expiry_date'),
        )
        messages.success(request, f'Medicine saved to {branch_obj.name} branch!')
        return redirect('medicine_list')

    return redirect('medicine_list')


@login_required
def medicine_update(request, pk):
    is_admin, user_branch = get_user_branch_and_role(request.user)
    medicine = get_object_or_404(Medicine, pk=pk)

    if not is_admin and medicine.branch != user_branch:
        messages.error(request, 'You cannot edit another branch medicine.')
        return redirect('medicine_list')

    if request.method == 'POST':
        if is_admin:
            branch_id = request.POST.get('branch')
            if branch_id:
                medicine.branch = Branch.objects.filter(id=branch_id).first()

        supplier_id = request.POST.get('supplier')
        medicine.supplier = Supplier.objects.filter(id=supplier_id).first() if supplier_id else None
        medicine.name = request.POST.get('name')
        medicine.generic_name = request.POST.get('generic_name')
        medicine.batch_no = request.POST.get('batch_no') or medicine.batch_no
        medicine.barcode = request.POST.get('barcode') or medicine.barcode
        medicine.purchase_price = request.POST.get('purchase_price') or 0
        medicine.selling_price = request.POST.get('selling_price') or 0
        medicine.stock_quantity = request.POST.get('stock_quantity') or 0
        medicine.damaged_quantity = request.POST.get('damaged_quantity') or 0
        medicine.expiry_date = request.POST.get('expiry_date')
        medicine.save()

        messages.success(request, 'Medicine updated successfully!')
        return redirect('medicine_list')

    medicines = Medicine.objects.select_related('branch', 'supplier').all().order_by('-id')
    if not is_admin and user_branch:
        medicines = medicines.filter(branch=user_branch)

    suppliers = Supplier.objects.all().order_by('company_name')
    branches = Branch.objects.all()

    return render(request, 'inventory/medicine_list.html', {
        'medicines': medicines,
        'suppliers': suppliers,
        'branches': branches,
        'is_admin': is_admin,
        'user_branch': user_branch,
        'edit_medicine': medicine,
    })


@login_required
def medicine_delete(request, pk):
    is_admin, user_branch = get_user_branch_and_role(request.user)
    medicine = get_object_or_404(Medicine, pk=pk)

    if not is_admin and medicine.branch != user_branch:
        messages.error(request, 'You cannot delete another branch medicine.')
        return redirect('medicine_list')

    medicine.delete()
    messages.success(request, 'Medicine deleted successfully!')
    return redirect('medicine_list')


@login_required
def stock_transfer(request):
    is_admin, user_branch = get_user_branch_and_role(request.user)
    is_manager = is_user_manager(request.user)

    if request.method == 'POST':
        medicine_id = request.POST.get('medicine')
        quantity = int(request.POST.get('quantity') or 0)
        note = request.POST.get('note', '').strip()

        source_med = get_object_or_404(Medicine, id=medicine_id)

        if is_admin:
            to_branch_id = request.POST.get('to_branch')
            to_branch = get_object_or_404(Branch, id=to_branch_id)
        else:
            to_branch = user_branch

        if not to_branch:
            messages.error(request, 'Your account has no branch assigned!')
            return redirect('stock_transfer')

        if source_med.branch == to_branch:
            messages.error(request, 'Cannot transfer to the same branch!')
            return redirect('stock_transfer')

        if quantity <= 0 or quantity > source_med.stock_quantity:
            messages.error(request, f'Invalid quantity! Available in {source_med.branch.name}: {source_med.stock_quantity}')
            return redirect('stock_transfer')

        # Admin হলে সরাসরি Approved হবে; Salesman বা অন্য ব্রাঞ্চের Manager হলে Pending Request যাবে
        if is_admin:
            execute_stock_move(source_med, to_branch, quantity)
            StockTransfer.objects.create(
                source_medicine=source_med,
                medicine_name=source_med.name,
                from_branch=source_med.branch,
                to_branch=to_branch,
                quantity=quantity,
                status='APPROVED',
                requested_by=request.user,
                approved_by=request.user,
                note=note
            )
            messages.success(request, f'Transferred {quantity} units of {source_med.name} to {to_branch.name}.')
        else:
            StockTransfer.objects.create(
                source_medicine=source_med,
                medicine_name=source_med.name,
                from_branch=source_med.branch,
                to_branch=to_branch,
                quantity=quantity,
                status='PENDING',
                requested_by=request.user,
                note=note
            )
            messages.info(request, f'Transfer request sent to {source_med.branch.name} Manager for approval!')

        return redirect('stock_transfer')

    all_medicines = Medicine.objects.select_related('branch', 'supplier').all().order_by('branch__name', 'name')

    if is_admin:
        available_medicines = all_medicines.filter(stock_quantity__gt=0)
    elif user_branch:
        available_medicines = all_medicines.filter(stock_quantity__gt=0).exclude(branch=user_branch)
    else:
        available_medicines = Medicine.objects.none()

    pending_transfers = StockTransfer.objects.filter(status='PENDING').select_related('from_branch', 'to_branch', 'requested_by').order_by('-transferred_at')
    if not is_admin and user_branch:
        pending_transfers = pending_transfers.filter(from_branch=user_branch) | pending_transfers.filter(to_branch=user_branch)

    completed_transfers = StockTransfer.objects.exclude(status='PENDING').select_related('from_branch', 'to_branch', 'requested_by', 'approved_by').order_by('-transferred_at')[:20]

    context = {
        'medicines': available_medicines,
        'all_medicines': all_medicines,
        'branches': Branch.objects.all(),
        'pending_transfers': pending_transfers,
        'transfers': completed_transfers,
        'is_admin': is_admin,
        'is_manager': is_manager,
        'user_branch': user_branch,
    }
    return render(request, 'inventory/stock_transfer.html', context)


@login_required
def approve_transfer(request, pk):
    is_admin, user_branch = get_user_branch_and_role(request.user)
    is_manager = is_user_manager(request.user)
    transfer = get_object_or_404(StockTransfer, pk=pk, status='PENDING')

    if not (is_admin or (is_manager and transfer.from_branch == user_branch)):
        messages.error(request, f'Only {transfer.from_branch.name} Manager or Admin can approve this request!')
        return redirect('stock_transfer')

    source_med = transfer.source_medicine or Medicine.objects.filter(
        branch=transfer.from_branch,
        name=transfer.medicine_name
    ).first()

    if not source_med or source_med.stock_quantity < transfer.quantity:
        messages.error(request, f'Insufficient stock in {transfer.from_branch.name} to approve!')
        return redirect('stock_transfer')

    execute_stock_move(source_med, transfer.to_branch, transfer.quantity)
    transfer.status = 'APPROVED'
    transfer.approved_by = request.user
    transfer.save()

    messages.success(request, f'Approved! {transfer.quantity} pcs of {transfer.medicine_name} moved to {transfer.to_branch.name}.')
    return redirect('stock_transfer')


@login_required
def reject_transfer(request, pk):
    is_admin, user_branch = get_user_branch_and_role(request.user)
    is_manager = is_user_manager(request.user)
    transfer = get_object_or_404(StockTransfer, pk=pk, status='PENDING')

    if not (is_admin or (is_manager and transfer.from_branch == user_branch)):
        messages.error(request, f'Only {transfer.from_branch.name} Manager or Admin can reject this request!')
        return redirect('stock_transfer')

    transfer.status = 'REJECTED'
    transfer.approved_by = request.user
    transfer.save()

    messages.warning(request, f'Transfer request for {transfer.medicine_name} rejected.')
    return redirect('stock_transfer')


@login_required
def export_inventory_csv(request):
    is_admin, user_branch = get_user_branch_and_role(request.user)

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="medicines_inventory.csv"'

    writer = csv.writer(response)
    writer.writerow(['ID', 'Name', 'Generic Name', 'Company/Supplier', 'Branch', 'Purchase Price', 'Selling Price', 'Stock', 'Expiry Date'])

    meds = Medicine.objects.select_related('supplier', 'branch').all()
    if not is_admin and user_branch:
        meds = meds.filter(branch=user_branch)

    for med in meds:
        company = (
            med.supplier.company_name
            if (med.supplier and getattr(med.supplier, 'company_name', None))
            else (med.supplier.name if med.supplier else 'N/A')
        )
        writer.writerow([
            med.id,
            med.name,
            med.generic_name,
            company,
            med.branch.name if med.branch else 'Main',
            med.purchase_price,
            med.selling_price,
            med.stock_quantity,
            med.expiry_date,
        ])
    return response