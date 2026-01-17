from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from .forms import SignUpForm, ItemForm, TransactionForm
from .models import Item, Transaction
from django.db.models import Sum

def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = SignUpForm()
    return render(request, 'inventory/signup.html', {'form': form})

@login_required
def dashboard(request):
    items = Item.objects.all()
    return render(request, 'inventory/dashboard.html', {'items': items})

@login_required
def add_item(request):
    if request.method == 'POST':
        form = ItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.created_by = request.user
            item.save()
            # Create initial transaction
            Transaction.objects.create(
                item=item,
                change_amount=item.quantity,
                transaction_type='ADD',
                user=request.user
            )
            return redirect('dashboard')
    else:
        form = ItemForm()
    return render(request, 'inventory/add_item.html', {'form': form})

@login_required
def remove_item(request, item_id):
    item = get_object_or_404(Item, id=item_id)
    if request.method == 'POST':
        amount = int(request.POST.get('amount', 0))
        if amount > 0 and amount <= item.quantity:
            item.quantity -= amount
            item.save()
            Transaction.objects.create(
                item=item,
                change_amount=-amount,
                transaction_type='REMOVE',
                user=request.user
            )
            return redirect('dashboard')
    return render(request, 'inventory/remove_item.html', {'item': item})

@login_required
def profile(request):
    user_items = Item.objects.filter(created_by=request.user)
    transactions = Transaction.objects.filter(user=request.user).order_by('-timestamp')
    return render(request, 'inventory/profile.html', {'user_items': user_items, 'transactions': transactions})

@login_required
def update_quantity(request, item_id):
    item = get_object_or_404(Item, id=item_id)
    if request.method == 'POST':
        action = request.POST.get('action')
        new_quantity = request.POST.get('new_quantity')
        
        if new_quantity:
            # Direct quantity update
            try:
                new_qty = int(new_quantity)
                if new_qty >= 0:
                    change = new_qty - item.quantity
                    item.quantity = new_qty
                    item.save()
                    
                    if change != 0:
                        Transaction.objects.create(
                            item=item,
                            change_amount=change,
                            transaction_type='ADD' if change > 0 else 'REMOVE',
                            user=request.user
                        )
            except ValueError:
                pass
        elif action == 'increment':
            item.quantity += 1
            item.save()
            Transaction.objects.create(
                item=item,
                change_amount=1,
                transaction_type='ADD',
                user=request.user
            )
        elif action == 'decrement' and item.quantity > 0:
            item.quantity -= 1
            item.save()
            Transaction.objects.create(
                item=item,
                change_amount=-1,
                transaction_type='REMOVE',
                user=request.user
            )
    
    return redirect('dashboard')


@login_required
def delete_item(request, item_id):
    item = get_object_or_404(Item, id=item_id)
    if request.method == 'POST':
        item.delete()
        return redirect('dashboard')
    return redirect('remove_item', item_id=item_id)

