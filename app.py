import os
import dash
from dash import dcc, html, Input, Output, State
import psycopg2
from flask_caching import Cache

app = dash.Dash(__name__)
server = app.server

# ── Redis-backed cache (shared across all gunicorn workers) ──────────────────
cache = Cache(
    server,
    config={
        "CACHE_TYPE": "redis",
        "CACHE_REDIS_URL": os.environ.get("REDIS_URL", "redis://localhost:6379"),
    },
)

# ── Postgres setup ────────────────────────────────────────────────────────────
def get_db():
    return psycopg2.connect(os.environ.get("DATABASE_URL"))

def init_db():
    """Create the calculations table if it doesn't exist."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS calculations (
            id        SERIAL PRIMARY KEY,
            num1      NUMERIC,
            num2      NUMERIC,
            result    NUMERIC,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    cur.close()
    conn.close()

def save_calculation(num1, num2, result):
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO calculations (num1, num2, result) VALUES (%s, %s, %s)",
        (num1, num2, result)
    )
    conn.commit()
    cur.close()
    conn.close()

def get_recent_calculations(limit=5):
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "SELECT num1, num2, result, created_at FROM calculations ORDER BY created_at DESC LIMIT %s",
        (limit,)
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

# Init DB on startup
init_db()

# ── Layout ────────────────────────────────────────────────────────────────────
app.layout = html.Div(
    style={
        "minHeight": "100vh",
        "display": "flex",
        "flexDirection": "column",
        "alignItems": "center",
        "justifyContent": "center",
        "background": "linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%)",
        "fontFamily": "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",
        "padding": "40px 20px",
    },
    children=[
        # ── Calculator card ──
        html.Div(
            style={
                "background": "rgba(255,255,255,0.05)",
                "backdropFilter": "blur(10px)",
                "borderRadius": "20px",
                "border": "1px solid rgba(255,255,255,0.1)",
                "padding": "48px",
                "width": "100%",
                "maxWidth": "420px",
                "boxShadow": "0 25px 50px rgba(0,0,0,0.4)",
                "marginBottom": "32px",
            },
            children=[
                html.H1("Number Adder", style={"color": "#e94560", "textAlign": "center", "marginBottom": "8px", "fontSize": "2rem", "fontWeight": "700"}),
                html.P("Enter two numbers and get their sum instantly.", style={"color": "rgba(255,255,255,0.5)", "textAlign": "center", "marginBottom": "36px", "fontSize": "0.9rem"}),

                html.Label("First Number", style={"color": "rgba(255,255,255,0.7)", "fontSize": "0.85rem", "marginBottom": "6px", "display": "block"}),
                dcc.Input(id="num1", type="number", placeholder="e.g. 42", style={"width": "100%", "padding": "12px 16px", "borderRadius": "10px", "border": "1px solid rgba(255,255,255,0.15)", "background": "rgba(255,255,255,0.08)", "color": "white", "fontSize": "1rem", "marginBottom": "20px", "boxSizing": "border-box"}),

                html.Label("Second Number", style={"color": "rgba(255,255,255,0.7)", "fontSize": "0.85rem", "marginBottom": "6px", "display": "block"}),
                dcc.Input(id="num2", type="number", placeholder="e.g. 58", style={"width": "100%", "padding": "12px 16px", "borderRadius": "10px", "border": "1px solid rgba(255,255,255,0.15)", "background": "rgba(255,255,255,0.08)", "color": "white", "fontSize": "1rem", "marginBottom": "28px", "boxSizing": "border-box"}),

                html.Button("Calculate Sum", id="btn", n_clicks=0, style={"width": "100%", "padding": "14px", "borderRadius": "10px", "border": "none", "background": "linear-gradient(90deg, #e94560, #c62a47)", "color": "white", "fontSize": "1rem", "fontWeight": "600", "cursor": "pointer", "marginBottom": "28px"}),

                html.Div(id="output", style={"textAlign": "center", "minHeight": "48px", "display": "flex", "alignItems": "center", "justifyContent": "center", "borderRadius": "10px", "background": "rgba(233,69,96,0.1)", "border": "1px solid rgba(233,69,96,0.2)", "color": "#e94560", "fontSize": "1.4rem", "fontWeight": "700"}),
            ],
        ),

        # ── Recent calculations card ──
        html.Div(
            style={
                "background": "rgba(255,255,255,0.05)",
                "backdropFilter": "blur(10px)",
                "borderRadius": "20px",
                "border": "1px solid rgba(255,255,255,0.1)",
                "padding": "32px",
                "width": "100%",
                "maxWidth": "420px",
                "boxShadow": "0 25px 50px rgba(0,0,0,0.4)",
            },
            children=[
                html.H3("Recent Calculations", style={"color": "rgba(255,255,255,0.8)", "marginBottom": "16px", "fontSize": "1rem", "fontWeight": "600"}),
                html.Div(id="history"),
            ],
        ),
    ],
)


# ── Callbacks ─────────────────────────────────────────────────────────────────
@app.callback(
    Output("output", "children"),
    Output("history", "children"),
    Input("btn", "n_clicks"),
    State("num1", "value"),
    State("num2", "value"),
    prevent_initial_call=True,
)
def add_numbers(n_clicks, num1, num2):
    if num1 is None or num2 is None:
        return "⚠ Please enter both numbers.", get_history_rows()

    result = num1 + num2
    save_calculation(num1, num2, result)          # persist to Postgres
    return f"{num1} + {num2} = {result}", get_history_rows()


@cache.memoize(timeout=10)   # Redis caches this for 10 seconds
def get_history_rows():
    rows = get_recent_calculations()
    if not rows:
        return html.P("No calculations yet.", style={"color": "rgba(255,255,255,0.3)", "fontSize": "0.85rem"})
    return html.Table(
        style={"width": "100%", "borderCollapse": "collapse"},
        children=[
            html.Thead(html.Tr([
                html.Th("Num 1", style={"color": "rgba(255,255,255,0.4)", "fontSize": "0.8rem", "textAlign": "left", "paddingBottom": "8px"}),
                html.Th("Num 2", style={"color": "rgba(255,255,255,0.4)", "fontSize": "0.8rem", "textAlign": "left", "paddingBottom": "8px"}),
                html.Th("Result", style={"color": "rgba(255,255,255,0.4)", "fontSize": "0.8rem", "textAlign": "left", "paddingBottom": "8px"}),
                html.Th("Time", style={"color": "rgba(255,255,255,0.4)", "fontSize": "0.8rem", "textAlign": "left", "paddingBottom": "8px"}),
            ])),
            html.Tbody([
                html.Tr([
                    html.Td(str(r[0]), style={"color": "white", "fontSize": "0.85rem", "padding": "4px 0"}),
                    html.Td(str(r[1]), style={"color": "white", "fontSize": "0.85rem"}),
                    html.Td(str(r[2]), style={"color": "#e94560", "fontSize": "0.85rem", "fontWeight": "600"}),
                    html.Td(r[3].strftime("%H:%M:%S"), style={"color": "rgba(255,255,255,0.4)", "fontSize": "0.8rem"}),
                ]) for r in rows
            ]),
        ]
    )

@server.route("/debug-db")
def debug_db():
    from flask import jsonify
    rows = get_recent_calculations(limit=50)
    return jsonify([
        {
            "num1": float(r[0]),
            "num2": float(r[1]),
            "result": float(r[2]),
            "time": str(r[3])
        }
        for r in rows
    ])

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8050, debug=False)
