from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import PeriodEntryForm
from django.contrib.auth.decorators import login_required
from datetime import date, timedelta
from .models import PeriodEntry, HealthNote, CycleData
from django.utils import timezone

def home(request):
    return render(request, 'core/home.html')

def register(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        password2 = request.POST['password2']

        if password == password2:
            if User.objects.filter(username=username).exists():
                messages.error(request, "Username already exists")
            elif User.objects.filter(email=email).exists():
                messages.error(request, "Email already registered")
            else:
                user = User.objects.create_user(username=username, email=email, password=password)
                user.save()
                login(request, user)
                return redirect('dashboard')
        else:
            messages.error(request, "Passwords do not match")

    return render(request, 'core/register.html')

def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            print(user, "logged in successfully")
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password")
    return render(request, 'core/login.html')

def user_logout(request):
    logout(request)
    return redirect('home')  # Redirect to home after logout


@login_required
def dashboard(request):
    from datetime import date, timedelta

    last_entry = PeriodEntry.objects.filter(user=request.user).order_by('-start_date').first()
    notification_message = "Please log your period details to start tracking 🌙"
    health_suggestions = []

    if last_entry:
        today = date.today()
        try:
            next_period = last_entry.predict_next_period()
        except Exception:
            next_period = last_entry.start_date + timedelta(days=28)
        try:
            ovulation_day = last_entry.get_ovulation_day()
        except Exception:
            ovulation_day = next_period - timedelta(days=14)

        days_until_period = (next_period - today).days
        days_until_ovulation = (ovulation_day - today).days

        # Notifications
        if days_until_period == 0:
            notification_message = "Your period starts today 🌸"
        elif 0 < days_until_period <= 5:
            notification_message = f"Your period is in {days_until_period} days."
        elif days_until_ovulation == 0:
            notification_message = "Your ovulation cycle starts today 💫"
        elif 0 < days_until_ovulation <= 5:
            notification_message = f"Your ovulation starts in {days_until_ovulation} days."
        else:
            notification_message = "You're in your normal cycle days 💖"

        # --- Smart Health Suggestion System ---
        # Determine current cycle phase
        days_since_start = (today - last_entry.start_date).days % 28
        if days_since_start <= 5:
            phase = "Menstrual"
        elif days_since_start <= 13:
            phase = "Follicular"
        elif days_since_start == 14:
            phase = "Ovulation"
        else:
            phase = "Luteal"

        # Gather recent notes
        notes = HealthNote.objects.filter(user=request.user).order_by('-date')[:3]
        symptoms = " ".join(
            (n.symptoms or "") + " " + (n.note or "")
            for n in notes
        ).lower()

        # Suggestions based on phase + symptoms
        if phase == "Menstrual":
            health_suggestions += [
                "Rest and drink plenty of water 💧",
                "Try warm compresses for cramps 🌸",
                "Include iron-rich foods like spinach and lentils 🥬",
            ]
        elif phase == "Follicular":
            health_suggestions += [
                "Perfect time for workouts 💪",
                "Eat protein-rich meals 🍳",
                "Plan focus tasks — your energy is high today ⚡",
            ]
        elif phase == "Ovulation":
            health_suggestions += [
                "You may feel more energetic 🌟",
                "Stay hydrated and go for light exercise 🧘‍♀️",
                "Eat antioxidant-rich foods like berries 🍓",
            ]
        else:  # Luteal
            health_suggestions += [
                "You may feel PMS — go easy on caffeine ☕",
                "Eat magnesium-rich foods (nuts, seeds, chocolate) 🍫",
                "Prioritize rest and sleep 😴",
            ]

        if "acne" in symptoms:
            health_suggestions.append("For acne, keep your skin clean and avoid oily foods 🧴")

        health_suggestions.append("Log your symptoms regularly to improve suggestions 📝")

    return render(request, "core/dashboard.html", {
        "notification_message": notification_message,
        "health_suggestions": health_suggestions
    })

def add_period(request):
    if request.method == 'POST':
        form = PeriodEntryForm(request.POST)
        if form.is_valid():
            period = form.save(commit=False)
            period.user = request.user
            period.save()
            return redirect('dashboard')  # or create a new 'period_history' page later
    else:
        form = PeriodEntryForm()
    return render(request, 'core/add_period.html', {'form': form})

@login_required
def prediction_view(request):
    user = request.user
    last_entry = PeriodEntry.objects.filter(user=user).order_by('-start_date').first()

    # ✅ Handle form submission
    if request.method == "POST":
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')

        if last_entry:
            last_entry.start_date = start_date
            last_entry.end_date = end_date
            last_entry.save()
        else:
            PeriodEntry.objects.create(user=user, start_date=start_date, end_date=end_date)

        return redirect('prediction')  # reload page to show updated prediction

    # ✅ Use the last logged period for predictions
    if not last_entry:
        return render(request, "core/prediction.html", {"message": "Please log your period to get predictions."})

    # ✅ Define cycle length (either from model or default)
    cycle_length = getattr(last_entry, 'cycle_length', 28)  # Default 28 days if not present in model

    # ✅ Predict next period date
    if hasattr(last_entry, 'predict_next_period'):
        next_period = last_entry.predict_next_period()
    else:
        next_period = last_entry.start_date + timedelta(days=cycle_length)

    # ✅ Calculate fertile window and other values
    fertile_window_start = next_period - timedelta(days=14)
    fertile_window_end = fertile_window_start + timedelta(days=5)

    days_left = (next_period - last_entry.end_date).days if last_entry.end_date else 0

    # ✅ Determine fertility status
    today = last_entry.start_date
    if fertile_window_start <= today <= fertile_window_end:
        fertility_status = "High Chance"
    elif (fertile_window_start - timedelta(days=2)) <= today <= (fertile_window_end + timedelta(days=2)):
        fertility_status = "Medium Chance"
    else:
        fertility_status = "Low Chance"

     # ✅ Prepare predictive data for graph
    days = list(range(1, cycle_length + 1))
    hormone_curve = []
    for day in days:
        if day <= 5:
            hormone_curve.append(0.3)  # menstrual phase
        elif day <= 13:
            hormone_curve.append(0.3 + (day - 5) * 0.07)
        elif day == 14:
            hormone_curve.append(1.0)  # ovulation peak
        else:
            hormone_curve.append(max(0.4, 1 - (day - 14) * 0.05))  # luteal phase

    alert_message = ""
    today = date.today()

     # Alert for upcoming period
    if (next_period - today).days <= 3 and (next_period - today).days >= 0:
        alert_message = "🔴 Upcoming Period: Prepare essentials!"

     # Alert for fertile window
    elif fertile_window_start <= today <= fertile_window_end:
        alert_message = "🩷 You’re in your Fertile Window! Stay hydrated and track ovulation."

     # Alert for delayed cycle
    elif today > next_period + timedelta(days=3):
        alert_message = "⚠️ Cycle seems delayed! Consider tracking symptoms or consulting your doctor."
    context = {
        "last_entry": last_entry,
        "next_period": next_period,
        "days_left": days_left,
        "fertile_window_start": fertile_window_start,
        "fertile_window_end": fertile_window_end,
        "fertility_status": fertility_status,
        "cycle_length": cycle_length,
        "days": days,
        "hormone_curve": hormone_curve,
        "alert_message": alert_message,
    }

    return render(request, "core/prediction.html", context)

@login_required
def predictions(request):
    # Get last logged period for current user
    last_entry = PeriodEntry.objects.filter(user=request.user).order_by('-start_date').first()

    # If user has no logged period, ask to add one
    if not last_entry:
        messages.warning(request, "Please add your period details first to get predictions.")
        return redirect('add_period')

    # If user updates dates from prediction page
    if request.method == "POST":
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')

        if start_date and end_date:
            last_entry.start_date = start_date
            last_entry.end_date = end_date
            last_entry.save()
            messages.success(request, "Your period data has been updated successfully!")

    # Generate prediction based on latest log
    next_period = last_entry.predict_next_period()
    ovulation_day = last_entry.get_ovulation_day()
    days_left = (next_period - date.today()).days

    fertile_window_start = ovulation_day - timedelta(days=3)
    fertile_window_end = ovulation_day + timedelta(days=1)

    # Fertility chance
    if fertile_window_start <= date.today() <= fertile_window_end:
        fertility_status = "High Chance"
    elif ovulation_day - timedelta(days=5) <= date.today() <= fertile_window_end + timedelta(days=2):
        fertility_status = "Medium Chance"
    else:
        fertility_status = "Low Chance"

        # Prepare data for template
    prediction_data = {
        "next_period": next_period,
        "days_left": days_left,
        "fertile_window_start": fertile_window_start,
        "fertile_window_end": fertile_window_end,
        "fertility_status": fertility_status,
        "last_entry": last_entry,
        "last_period": last_entry.start_date,   # 👈 Added
        "cycle_length": 28,  # 👈 Default or make it user-specific if you have stored it
    }

    return render(request, "core/prediction.html", prediction_data)



@login_required
def health_notes(request):
    if request.method == "POST":
        mood = request.POST.get("mood")
        symptoms = request.POST.get("symptoms")
        note = request.POST.get("note")

        # Validate empty form
        if not (mood or symptoms or note):
            messages.warning(request, "Please fill in at least one field before saving.")
            return redirect("health_notes")

        # 💥 Delete old notes before saving the new one
        HealthNote.objects.filter(user=request.user).delete()

        # Save the new note
        HealthNote.objects.create(
            user=request.user,
            mood=mood,
            symptoms=symptoms,
            note=note
        )

        messages.success(request, "Your new note has been saved! (Old ones were removed.)")
        return redirect("health_notes")

    notes = HealthNote.objects.filter(user=request.user).order_by("-date")
    return render(request, "core/health_notes.html", {"notes": notes})

