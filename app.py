import dash
from dash import dcc, html, Input, Output, State

app = dash.Dash(__name__)
server = app.server  # Required for gunicorn to serve the app

app.layout = html.Div(
    style={
        "minHeight": "100vh",
        "display": "flex",
        "alignItems": "center",
        "justifyContent": "center",
        "background": "linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%)",
        "fontFamily": "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",
    },
    children=[
        html.Div(
            style={
                "background": "rgba(255, 255, 255, 0.05)",
                "backdropFilter": "blur(10px)",
                "borderRadius": "20px",
                "border": "1px solid rgba(255,255,255,0.1)",
                "padding": "48px",
                "width": "100%",
                "maxWidth": "420px",
                "boxShadow": "0 25px 50px rgba(0,0,0,0.4)",
            },
            children=[
                html.H1(
                    "Number Adder",
                    style={
                        "color": "#e94560",
                        "textAlign": "center",
                        "marginBottom": "8px",
                        "fontSize": "2rem",
                        "fontWeight": "700",
                        "letterSpacing": "-0.5px",
                    },
                ),
                html.P(
                    "Enter two numbers and get their sum instantly.",
                    style={
                        "color": "rgba(255,255,255,0.5)",
                        "textAlign": "center",
                        "marginBottom": "36px",
                        "fontSize": "0.9rem",
                    },
                ),

                # Input 1
                html.Label("First Number", style={"color": "rgba(255,255,255,0.7)", "fontSize": "0.85rem", "marginBottom": "6px", "display": "block"}),
                dcc.Input(
                    id="num1",
                    type="number",
                    placeholder="e.g. 42",
                    debounce=False,
                    style={
                        "width": "100%",
                        "padding": "12px 16px",
                        "borderRadius": "10px",
                        "border": "1px solid rgba(255,255,255,0.15)",
                        "background": "rgba(255,255,255,0.08)",
                        "color": "white",
                        "fontSize": "1rem",
                        "marginBottom": "20px",
                        "boxSizing": "border-box",
                        "outline": "none",
                    },
                ),

                # Input 2
                html.Label("Second Number", style={"color": "rgba(255,255,255,0.7)", "fontSize": "0.85rem", "marginBottom": "6px", "display": "block"}),
                dcc.Input(
                    id="num2",
                    type="number",
                    placeholder="e.g. 58",
                    debounce=False,
                    style={
                        "width": "100%",
                        "padding": "12px 16px",
                        "borderRadius": "10px",
                        "border": "1px solid rgba(255,255,255,0.15)",
                        "background": "rgba(255,255,255,0.08)",
                        "color": "white",
                        "fontSize": "1rem",
                        "marginBottom": "28px",
                        "boxSizing": "border-box",
                        "outline": "none",
                    },
                ),

                # Button
                html.Button(
                    "Calculate Sum",
                    id="btn",
                    n_clicks=0,
                    style={
                        "width": "100%",
                        "padding": "14px",
                        "borderRadius": "10px",
                        "border": "none",
                        "background": "linear-gradient(90deg, #e94560, #c62a47)",
                        "color": "white",
                        "fontSize": "1rem",
                        "fontWeight": "600",
                        "cursor": "pointer",
                        "letterSpacing": "0.5px",
                        "marginBottom": "28px",
                        "transition": "opacity 0.2s",
                    },
                ),

                # Output
                html.Div(
                    id="output",
                    style={
                        "textAlign": "center",
                        "minHeight": "48px",
                        "display": "flex",
                        "alignItems": "center",
                        "justifyContent": "center",
                        "borderRadius": "10px",
                        "background": "rgba(233, 69, 96, 0.1)",
                        "border": "1px solid rgba(233, 69, 96, 0.2)",
                        "color": "#e94560",
                        "fontSize": "1.4rem",
                        "fontWeight": "700",
                    },
                ),
            ],
        )
    ],
)


@app.callback(
    Output("output", "children"),
    Input("btn", "n_clicks"),
    State("num1", "value"),
    State("num2", "value"),
    prevent_initial_call=True,
)
def add_numbers(n_clicks, num1, num2):
    if num1 is None or num2 is None:
        return "⚠ Please enter both numbers."
    result = num1 + num2
    return f"{num1} + {num2} = {result}"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8050, debug=False)
