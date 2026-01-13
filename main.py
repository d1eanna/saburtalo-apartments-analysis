import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score



df = pd.read_excel("saburtalo_apartments_clean.xlsx")



mean_price = df["price"].mean()
std_price = df["price"].std()
median_price = df["price"].median()

print("\nფასის სტატისტიკები:")
print("საშუალო ფასი:", round(mean_price, 2))
print("სტანდარტული გადახრა:", round(std_price, 2))
print("პროცენტილი:", median_price)

# წრფივი რეგრესია. ფასის ცვალებადობა ფართის მიხედვით

X_linear = df[["area_m2"]]
y = df["price"]

X_train, X_test, y_train, y_test = train_test_split(
    X_linear, y, test_size=0.2, random_state=42
)

linear_model = LinearRegression()
linear_model.fit(X_train, y_train)

y_pred_linear = linear_model.predict(X_test)
r2_linear = r2_score(y_test, y_pred_linear)

print("\nწრფივი რეგრესია:")
print("ფასი კვადრატულ მეტრზე:", round(linear_model.coef_[0], 2))
print("ეფექტურობა:", round(r2_linear, 3))

# მრავლობითი რეგრესია. ფასის ცვალებადობა ფართის და ოთახების მიხედვით

X_multi = df[["area_m2", "rooms"]]

X_train, X_test, y_train, y_test = train_test_split(
    X_multi, y, test_size=0.2, random_state=42
)

multi_model = LinearRegression()
multi_model.fit(X_train, y_train)

y_pred_multi = multi_model.predict(X_test)
r2_multi = r2_score(y_test, y_pred_multi)

print("\nმრავლობითი რეგრესია:")
print("ფასი კვადრატულ მეტრზე:", round(multi_model.coef_[0], 2))
print("ფასი ოთახზე:", round(multi_model.coef_[1], 2))
print("ეფექტურობა:", round(r2_multi, 3))

# დამატებითი ფუნქციონალი მოდელების შედარება

print("\nმოდელების შედარება:")

if r2_multi > r2_linear:
    print("მრავლობითი რეგრესია უფრო ეფექტურია")
else:
    print("წრფივი რეგრესია უფრო ეფექტურია")

