from flask import Flask, render_template, request, redirect, url_for, session
import pickle
import os
import json
import hashlib

app = Flask(__name__)
app.secret_key = "change_this_to_a_secure_secret"

USER_DATA_PATH = os.path.join(os.path.dirname(__file__), "users.json")

# Load trained model
model = pickle.load(open("calorie_model.pkl", "rb"))


def load_users():
    if not os.path.exists(USER_DATA_PATH):
        return {}
    with open(USER_DATA_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def save_users(users):
    with open(USER_DATA_PATH, "w", encoding="utf-8") as file:
        json.dump(users, file, indent=2)


def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    message = None
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        users = load_users()

        if not email or not password:
            message = "Please enter both email and password."
        elif email not in users:
            message = "No account found with that email."
        elif users[email]["password"] != hash_password(password):
            message = "Incorrect email or password."
        else:
            session["user"] = email
            return redirect(url_for("predict"))

    return render_template("login.html", message=message)


@app.route("/register", methods=["GET", "POST"])
def register():
    message = None
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        users = load_users()

        if not (name and email and password and confirm_password):
            message = "Please complete all registration fields."
        elif password != confirm_password:
            message = "Passwords do not match."
        elif email in users:
            message = "This email is already registered. Please login."
        else:
            users[email] = {
                "name": name,
                "password": hash_password(password)
            }
            save_users(users)
            return redirect(url_for("login"))

    return render_template("register.html", message=message)


@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    message = None
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        users = load_users()

        if not email:
            message = "Please enter your registered email."
        elif email not in users:
            message = "No account found with that email."
        elif not password or not confirm_password:
            message = "Please enter and confirm your new password."
        elif password != confirm_password:
            message = "Passwords do not match."
        else:
            users[email]["password"] = hash_password(password)
            save_users(users)
            return redirect(url_for("login"))

    return render_template("forgot_password.html", message=message)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# Food recommendation function
def recommend_food(calories, diet):
    if diet == 0:  # Veg
        if calories < 1800:
            return """
            <strong>Low Calorie - Veg Diet:</strong><br>
            • <strong>Fruits:</strong> Apples, Oranges, Bananas, Grapes, Watermelon, Kiwi, Papaya<br>
            • <strong>Vegetables:</strong> Lettuce, Tomatoes, Cucumbers, Broccoli, Carrots, Spinach, Bell Peppers<br>
            • <strong>Grains:</strong> Oats, Brown Rice, Quinoa<br>
            • <strong>Dairy:</strong> Low-fat Yogurt, Milk, Paneer (in moderation)<br>
            • <strong>Snacks:</strong> Unsalted Nuts, Seeds, Salads
            """
        elif calories < 2200:
            return """
            <strong>Medium Calorie - Veg Diet:</strong><br>
            • <strong>Grains:</strong> Rice, Chapati, Whole Wheat Bread, Brown Rice<br>
            • <strong>Proteins:</strong> Dal, Lentils, Chickpeas, Black Beans, Paneer<br>
            • <strong>Vegetables:</strong> Broccoli, Carrots, Spinach, Capsicum, Cauliflower, Peas<br>
            • <strong>Dairy:</strong> Cheese, Milk, Yogurt, Curd<br>
            • <strong>Others:</strong> Nuts, Seeds, Olive Oil in moderation
            """
        elif calories < 2600:
            return """
            <strong>High Calorie - Veg Diet:</strong><br>
            • <strong>Grains:</strong> Chapati, Rice, Roti, Whole Wheat Bread, Oats<br>
            • <strong>Proteins:</strong> Paneer, Tofu, Tempeh, Dal, Lentils, Chickpeas<br>
            • <strong>Dairy:</strong> Curd, Milk, Cheese, Yogurt, Ghee (limited)<br>
            • <strong>Vegetables:</strong> Mixed Vegetables, Mushrooms, Corn, Green Beans<br>
            • <strong>Fruits:</strong> Grapes, Mangoes, Peaches, Apricots<br>
            • <strong>Dry Fruits:</strong> Almonds, Cashews, Raisins, Walnuts
            """
        else:
            return """
            <strong>Very High Calorie - Veg Diet:</strong><br>
            • <strong>Energy Drinks:</strong> Banana Shake, Mango Lassi, Milkshakes with Nuts<br>
            • <strong>Dry Fruits:</strong> Almonds, Walnuts, Cashews, Pistachios, Dates, Dried Mango<br>
            • <strong>Proteins:</strong> Soyabean, Paneer, Tempeh, Tofu, Chickpeas<br>
            • <strong>Dairy:</strong> Yogurt Parfait with Nuts, Full-fat Yogurt, Cheese<br>
            • <strong>Grains:</strong> Whole Wheat Bread, Roti with Ghee, Rice<br>
            • <strong>Fresh Juices:</strong> Orange, Mango, Papaya Juice
            """

    elif diet == 1:  # Non-Veg
        if calories < 1800:
            return """
            <strong>Low Calorie - Non-Veg Diet:</strong><br>
            • <strong>Proteins:</strong> Grilled Chicken Breast, Boiled Eggs, White Fish, Tuna<br>
            • <strong>Vegetables:</strong> Broccoli, Carrots, Lettuce, Tomatoes, Cucumbers<br>
            • <strong>Fruits:</strong> Berries, Apples, Kiwi, Oranges, Watermelon<br>
            • <strong>Dairy:</strong> Low-fat Yogurt, Skimmed Milk<br>
            • <strong>Others:</strong> Brown Rice, Oats, Green Salad
            """
        elif calories < 2200:
            return """
            <strong>Medium Calorie - Non-Veg Diet:</strong><br>
            • <strong>Proteins:</strong> Chicken Curry, Fish (Salmon, Tuna, Mackerel), Eggs, Mutton<br>
            • <strong>Grains:</strong> Rice, Chapati, Brown Bread, Oats<br>
            • <strong>Vegetables:</strong> Mixed Vegetables, Carrots, Broccoli, Green Beans, Bell Peppers<br>
            • <strong>Dairy:</strong> Yogurt, Milk, Cheese<br>
            • <strong>Seasonings:</strong> Garlic, Ginger, Turmeric, Chili
            """
        elif calories < 2600:
            return """
            <strong>High Calorie - Non-Veg Diet:</strong><br>
            • <strong>Proteins:</strong> Fish, Chicken, Eggs, Turkey, Prawns, Lamb<br>
            • <strong>Grains:</strong> Chapati, Rice, Whole Wheat Bread, Roti<br>
            • <strong>Dairy:</strong> Milk, Yogurt, Cheese, Curd<br>
            • <strong>Vegetables:</strong> Mixed Salad, Mushrooms, Corn, Green Beans<br>
            • <strong>Fruits:</strong> Pineapple, Kiwi, Mangoes, Grapes<br>
            • <strong>Nuts:</strong> Almonds, Cashews, Walnuts (in moderation)
            """
        else:
            return """
            <strong>Very High Calorie - Non-Veg Diet:</strong><br>
            • <strong>Proteins:</strong> Chicken, Beef Stir-fry, Seafood, Mutton, Fish, Eggs<br>
            • <strong>Energy Foods:</strong> Banana Shake with Eggs, Meat Stew with Bread<br>
            • <strong>Dry Fruits:</strong> Almonds, Walnuts, Cashews, Raisins<br>
            • <strong>Grains:</strong> Chapati with Ghee, Rice, Whole Wheat Bread<br>
            • <strong>Dairy:</strong> Full-fat Yogurt, Cheese, Milk<br>
            • <strong>Fresh Fruits:</strong> Bananas, Mangoes, Grapes with Nuts
            """

    else:  # Vegan
        if calories < 1800:
            return """
            <strong>Low Calorie - Vegan Diet:</strong><br>
            • <strong>Fruits:</strong> Strawberries, Blueberries, Bananas, Apples, Oranges, Watermelon<br>
            • <strong>Vegetables:</strong> Lettuce, Tomatoes, Cucumbers, Broccoli, Spinach, Bell Peppers<br>
            • <strong>Grains:</strong> Oats, Brown Rice, Whole Wheat Bread<br>
            • <strong>Nuts & Seeds:</strong> Almonds, Cashews, Chia Seeds, Flax Seeds<br>
            • <strong>Others:</strong> Chickpeas, Lentils, Green Salad
            """
        elif calories < 2200:
            return """
            <strong>Medium Calorie - Vegan Diet:</strong><br>
            • <strong>Proteins:</strong> Tofu, Tempeh, Dal, Lentils, Chickpeas, Black Beans<br>
            • <strong>Grains:</strong> Brown Rice, Chapati, Quinoa, Whole Wheat Bread<br>
            • <strong>Vegetables:</strong> Kale, Bell Peppers, Broccoli, Carrots, Green Beans, Mushrooms<br>
            • <strong>Nuts & Seeds:</strong> Almonds, Sunflower Seeds, Pumpkin Seeds<br>
            • <strong>Others:</strong> Olive Oil (in moderation), Herbs & Spices
            """
        elif calories < 2600:
            return """
            <strong>High Calorie - Vegan Diet:</strong><br>
            • <strong>Proteins:</strong> Tofu, Tempeh, Seitan, Dal, Chickpeas, Lentils, Black Beans<br>
            • <strong>Grains:</strong> Chapati, Brown Rice, Oats, Roti, Whole Wheat Bread<br>
            • <strong>Vegetables:</strong> Mixed Vegetables, Corn, Mushrooms, Green Beans<br>
            • <strong>Fruits:</strong> Melon, Peaches, Mangoes, Bananas, Grapes<br>
            • <strong>Dry Fruits:</strong> Almonds, Walnuts, Cashews, Dates<br>
            • <strong>Others:</strong> Peanut Butter, Tahini, Coconut Oil
            """
        else:
            return """
            <strong>Very High Calorie - Vegan Diet:</strong><br>
            • <strong>Energy Drinks:</strong> Banana Shake with Almond Milk, Fruit Smoothies with Nut Butter<br>
            • <strong>Dry Fruits:</strong> Almonds, Walnuts, Cashews, Pistachios, Dates, Raisins<br>
            • <strong>Proteins:</strong> Tofu, Tempeh, Seitan, Chickpeas, Lentils, Peanuts<br>
            • <strong>Plant-based Dairy:</strong> Soy Milk, Almond Milk, Oat Milk, Plant-based Yogurt<br>
            • <strong>Grains:</strong> Whole Wheat Roti with Oil, Brown Rice, Oats<br>
            • <strong>Fresh Fruits:</strong> Banana, Mango, Grapes with Nuts & Seeds
            """


# Prediction route
@app.route("/predict", methods=["GET", "POST"])
def predict():
    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "GET":
        return render_template("index.html", user=session.get("user"))

    try:
        age = int(request.form["age"])
        gender = int(request.form["gender"])
        height = float(request.form["height"])
        weight = float(request.form["weight"])
        activity = int(request.form["activity"])
        diet = int(request.form["diet"])
        bmi = round(weight / ((height / 100) ** 2), 2)

        prediction = model.predict([[age, gender, height, weight, activity, diet, bmi]])
        calories = round(prediction[0], 2)
        food = recommend_food(calories, diet)

        return render_template("result.html", calories=calories, food=food, user=session.get("user"))
    except Exception as e:
        return render_template("index.html", user=session.get("user"), error=str(e))


if __name__ == "__main__":
    app.run(debug=True)
