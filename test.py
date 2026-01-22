from flask import Flask, render_template, request
import matplotlib.pyplot as plt

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def home():

    predicted_yield = None
    yield_percentage = None
    graph_file = None

    if request.method == "POST":

        base_yield = float(request.form["base_yield"])
        seed = float(request.form["seed"])
        water = float(request.form["water"])
        fertilizer = float(request.form["fertilizer"])
        sowing = float(request.form["sowing"])

        # Yield calculation
        predicted_yield = base_yield * seed * water * fertilizer * sowing
        yield_percentage = (predicted_yield / base_yield) * 100

        # Plot graph
        plt.figure(figsize=(6,4))
        plt.bar(["Predicted Yield %"], [yield_percentage])
        plt.ylim(0,120)
        plt.ylabel("Yield Percentage")
        plt.title("Predicted Crop Yield")

        graph_file = "static/yield_chart.png"
        plt.savefig(graph_file)
        plt.close()

    return render_template("temperature.html",
                           predicted_yield=predicted_yield,
                           yield_percentage=yield_percentage,
                           graph_file=graph_file)

if __name__ == "__main__":
    app.run(debug=True)
