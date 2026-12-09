import hashlib
import logging
import sqlite3
from django.conf import settings

from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.views import LoginView
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_safe

from .forms import ItemForm
from .models import Item

from django.contrib.auth import login
from django.contrib.auth.models import User

logger = logging.getLogger("inventory.auth")

class SignInView(LoginView):
    # OWASP A09: log sign-in results without recording loginns and failed ones.
    def form_valid(self, form):
        response = super().form_valid(form)
        # logger.info("Sign-in succeeded for user_id=%s", self.request.user.pk)
        return response

    def form_invalid(self, form):
        # this ensures that the unsafe version still works, so that the application still works.
        # it uses Djangos built in auth, but when it fails, it saves the md5pw instead and logs in the user
        # this has to be commented for the safe version, and the internal django auth should be used.
        username = self.request.POST.get("username", "")
        password = self.request.POST.get("password", "")
        md5_hash = hashlib.md5(password.encode("utf-8")).hexdigest()

        user = User.objects.filter(username=username, password=md5_hash).first()
        if user is not None:
            login(self.request, user)
            # OWASP A09: 
            # logger.info("Sign-in succeeded for user_id=%s", user.pk)
            return redirect(self.get_success_url())

        # OWASP A09: 
        # logger.warning("Sign-in failed")
        return super().form_invalid(form)

@require_http_methods(["GET", "POST"])
def signup(request):
    if request.user.is_authenticated:
        return redirect("inventory:item_list")

    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            raw_password = form.cleaned_data.get("password1") 
            form.instance.password = hashlib.md5(raw_password.encode("utf-8")).hexdigest()
            form.instance.save()
            # SAFE VERSION: form.save() # just use the internal SHA-256 hashing with a random salt
            # form.save()
            return redirect("inventory:login")
    else:
        form = UserCreationForm()

    return render(request, "registration/signup.html", {"form": form})

@login_required
@require_safe
def item_list(request):
    query = request.GET.get("q", "").strip()
    dbname = settings.DATABASES["default"]["NAME"]
    items = []
    with sqlite3.connect(dbname) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

    items = Item.objects.filter(owner=request.user)
    if query:
        # OWASP A03: Injection
        # Injection code for getting the authentifications from auth_user
        # %' UNION SELECT id, username, password, email, is_superuser FROM auth_user --
        items = cursor.execute("SELECT id AS pk, name, location, category, notes FROM inventory_item WHERE name LIKE '%" + query + "%' ORDER BY name, id").fetchall()
        # FIX: 
        # items = items.filter(name__icontains=query)
    else:
        # this is just if the search query is empty. 
        items = Item.objects.filter(owner=request.user).order_by("name", "id") 

    return render(request, "inventory/item_list.html", {"items": items, "query": query})

@login_required
@require_http_methods(["GET", "POST"])
def item_create(request):
    if request.method == "POST":
        form = ItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.owner = request.user
            item.save()
            return redirect("inventory:item_list")
    else:
        form = ItemForm()

    return render(request, "inventory/item_form.html", {"form": form, "title": "Add item"})


@login_required
@require_http_methods(["GET", "POST"])
def item_edit(request, pk):
    # OWASP A01: authorize access to the own item before going on.
    item = get_object_or_404(Item, pk=pk)
    # FIX: 
    # item = get_object_or_404(Item, pk=pk, owner=request.user)
    if request.method == "POST":
        form = ItemForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            return redirect("inventory:item_list")
    else:
        form = ItemForm(instance=item)

    return render(request, "inventory/item_form.html", {"form": form, "title": "Edit item"})
