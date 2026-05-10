from django.shortcuts import render, redirect

from django.contrib.auth.models import User

from django.contrib.auth import authenticate, login, logout

from django.contrib import messages

from django.contrib.auth.decorators import login_required

from .models import Expense

from .forms import ExpenseForm


# Smart Category Prediction
def predict_category(title):

    title = title.lower()

    categories = {

        'Food': [
            'pizza',
            'burger',
            'food',
            'coffee',
            'tea',
            'restaurant'
        ],

        'Travel': [
            'uber',
            'ola',
            'bus',
            'train',
            'flight',
            'petrol'
        ],

        'Entertainment': [
            'movie',
            'netflix',
            'amazon prime',
            'game'
        ],

        'Shopping': [
            'shirt',
            'shoe',
            'amazon',
            'flipkart'
        ],
    }

    for category, keywords in categories.items():

        for word in keywords:

            if word in title:

                return category

    return 'Other'


# Home Page
def home(request):

    return render(request, 'home.html')


# Signup
def signup_view(request):

    if request.method == 'POST':

        username = request.POST.get('username')

        email = request.POST.get('email')

        password = request.POST.get('password')

        # Check existing username
        if User.objects.filter(username=username).exists():

            messages.error(
                request,
                'Username already exists'
            )

            return redirect('signup')

        # Create user
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        user.save()

        messages.success(
            request,
            'Account created successfully'
        )

        return redirect('login')

    return render(request, 'signup.html')


# Login
def login_view(request):

    if request.method == 'POST':

        username = request.POST.get('username')

        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            return redirect('dashboard')

        else:

            messages.error(
                request,
                'Invalid username or password'
            )

    return render(request, 'login.html')


# Logout
def logout_view(request):

    logout(request)

    return redirect('home')


# Dashboard
@login_required(login_url='login')
def dashboard(request):

    # Get user expenses
    expenses = Expense.objects.filter(
        user=request.user
    ).order_by('-date')

    # Total expense amount
    total_expense = 0

    for expense in expenses:

        total_expense += expense.amount

    # Total transactions
    total_transactions = expenses.count()

    # Category-wise data
    category_data = {}

    for expense in expenses:

        category = expense.category

        if category in category_data:

            category_data[category] += float(
                expense.amount
            )

        else:

            category_data[category] = float(
                expense.amount
            )

    # Convert dictionary to lists
    labels = list(category_data.keys())

    data = list(category_data.values())

    # Empty form
    form = ExpenseForm()

    # Save expense
    if request.method == 'POST':

        form = ExpenseForm(request.POST)

        if form.is_valid():

            expense = form.save(commit=False)

            expense.user = request.user

            # Auto category prediction
            if not expense.category:

                expense.category = predict_category(
                    expense.title
                )

            expense.save()

            return redirect('dashboard')

    context = {

        'expenses': expenses,

        'form': form,

        'total_expense': total_expense,

        'total_transactions': total_transactions,

        'labels': labels,

        'data': data,
    }

    return render(
        request,
        'dashboard.html',
        context
    )


# Edit Expense
@login_required(login_url='login')
def edit_expense(request, id):

    expense = Expense.objects.get(
        id=id,
        user=request.user
    )

    form = ExpenseForm(instance=expense)

    if request.method == 'POST':

        form = ExpenseForm(
            request.POST,
            instance=expense
        )

        if form.is_valid():

            updated_expense = form.save(commit=False)

            # Auto predict category again
            updated_expense.category = predict_category(
                updated_expense.title
            )

            updated_expense.save()

            return redirect('dashboard')

    context = {

        'form': form
    }

    return render(
        request,
        'edit_expense.html',
        context
    )


# Delete Expense
@login_required(login_url='login')
def delete_expense(request, id):

    expense = Expense.objects.get(
        id=id,
        user=request.user
    )

    expense.delete()

    return redirect('dashboard')