# django related imports
from django.shortcuts import render, redirect
from django.contrib import messages

# authentication related
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required


# -------------------- #
# authentication
# -------------------- #
def login_user(request):
    if request.method == 'POST':
            username = request.POST['username']
            password = request.POST['password']
            
            user = authenticate(request, username=username, password=password)

            if user is not None:
                login(request, user)
                return redirect('core:render_index')
            else:
                messages.warning(request, 'Invalid username or password.')

    return render(request, 'core/login.html') 


@login_required
def logout_user(request):
    logout(request)
    messages.success(request, 'Successfully logged out')
    return redirect('core:login_user')