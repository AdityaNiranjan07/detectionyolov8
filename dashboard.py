from flask import Flask, render_template_string
import pandas as pd

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Detection Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: Arial, sans-serif; background: #0f0f0f; color: #fff; padding: 20px; }
        h1 { text-align: center; color: #00e5ff; margin-bottom: 8px; font-size: 2rem; }
        .subtitle { text-align: center; color: #aaa; margin-bottom: 30px; font-size: 0.95rem; }
        .section-title { color: #00e5ff; font-size: 1.1rem; margin-bottom: 6px; }
        .section-desc { color: #888; font-size: 0.85rem; margin-bottom: 20px; }
        .stats { display: flex; justify-content: center; gap: 20px; flex-wrap: wrap; margin-bottom: 10px; }
        .card { background: #1e1e1e; border-radius: 12px; padding: 20px 30px; text-align: center; border: 1px solid #333; min-width: 150px; }
        .card h2 { font-size: 2rem; color: #00e5ff; }
        .card p { color: #aaa; margin-top: 5px; font-size: 0.85rem; }
        .card .desc { color: #666; font-size: 0.75rem; margin-top: 6px; font-style: italic; }
        .charts { display: flex; gap: 20px; flex-wrap: wrap; justify-content: center; margin-bottom: 30px; }
        .chart-box { background: #1e1e1e; border-radius: 12px; padding: 20px; border: 1px solid #333; width: 500px; }
        .chart-box h3 { color: #00e5ff; margin-bottom: 6px; text-align: center; }
        .chart-box .desc { color: #777; font-size: 0.8rem; text-align: center; margin-bottom: 15px; font-style: italic; }
        table { width: 100%; border-collapse: collapse; background: #1e1e1e; border-radius: 12px; overflow: hidden; }
        th { background: #00e5ff; color: #000; padding: 12px; text-align: left; font-size: 0.9rem; }
        th .th-desc { font-weight: normal; font-size: 0.75rem; color: #333; display: block; }
        td { padding: 10px 12px; border-bottom: 1px solid #333; color: #ddd; }
        tr:hover { background: #2a2a2a; }
        .table-box { background: #1e1e1e; border-radius: 12px; padding: 20px; border: 1px solid #333; margin-top: 10px; overflow-x: auto; }
        .table-box h3 { color: #00e5ff; margin-bottom: 6px; }
        .table-box .desc { color: #777; font-size: 0.8rem; margin-bottom: 15px; font-style: italic; }
        .explainer { background: #1a1a2e; border-left: 4px solid #00e5ff; padding: 15px 20px; border-radius: 8px; margin-bottom: 30px; color: #bbb; font-size: 0.88rem; line-height: 1.7; }
        .explainer strong { color: #00e5ff; }
    </style>
</head>
<body>
    <h1>🎯 Object Detection Dashboard</h1>
    <p class="subtitle">AI-powered analysis using YOLOv8 — automatically detects and tracks objects in video</p>

    <div class="explainer">
        <strong>📖 How to read this dashboard:</strong><br>
        This dashboard shows the results of running an AI model on a video. The AI scanned every frame of the video and identified objects like people, cars, bicycles etc.
        Each object was given a <strong>unique ID</strong> so it could be tracked as it moves across frames.
        <strong>Total Detections</strong> counts every time an object appeared in any frame — so one person walking across 100 frames counts as 100 detections.
        <strong>Unique IDs</strong> tells you how many individual objects were actually seen in total throughout the video.
    </div>

    <div class="stats">
        <div class="card">
            <h2>{{ total_detections }}</h2>
            <p>Total Detections</p>
            <div class="desc">Every object spotted across all frames combined</div>
        </div>
        <div class="card">
            <h2>{{ total_frames }}</h2>
            <p>Frames Processed</p>
            <div class="desc">Number of video frames the AI analyzed</div>
        </div>
        <div class="card">
            <h2>{{ unique_objects }}</h2>
            <p>Object Types Found</p>
            <div class="desc">Different categories of objects detected (e.g. car, person)</div>
        </div>
        <div class="card">
            <h2>{{ total_ids }}</h2>
            <p>Unique IDs Tracked</p>
            <div class="desc">Total individual objects tracked throughout the video</div>
        </div>
    </div>

    <br>
    <div class="charts">
        <div class="chart-box">
            <h3>📊 Detections by Object Type</h3>
            <p class="desc">Shows which type of object appeared most across all frames</p>
            <canvas id="barChart"></canvas>
        </div>
        <div class="chart-box">
            <h3>🥧 Object Distribution</h3>
            <p class="desc">Shows the proportion of each object type out of all detections</p>
            <canvas id="pieChart"></canvas>
        </div>
    </div>

    <div class="table-box">
        <h3>📋 Object Summary</h3>
        <p class="desc">A breakdown of every object type the AI found — how many times it appeared, how many unique ones were tracked, and when they were first and last seen</p>
        <table>
            <tr>
                <th>Object <span class="th-desc">Type of object detected</span></th>
                <th>Total Detections <span class="th-desc">Appearances across all frames</span></th>
                <th>Unique IDs <span class="th-desc">Individual objects tracked</span></th>
                <th>First Seen <span class="th-desc">Frame it first appeared</span></th>
                <th>Last Seen <span class="th-desc">Frame it last appeared</span></th>
            </tr>
            {% for row in summary %}
            <tr>
                <td>{{ row.object }}</td>
                <td>{{ row.total }}</td>
                <td>{{ row.unique_ids }}</td>
                <td>Frame {{ row.first_frame }}</td>
                <td>Frame {{ row.last_frame }}</td>
            </tr>
            {% endfor %}
        </table>
    </div>

    <script>
        const labels = {{ labels | safe }};
        const counts = {{ counts | safe }};
        const colors = labels.map((_, i) => `hsl(${i * 360 / labels.length}, 70%, 60%)`);

        new Chart(document.getElementById('barChart'), {
            type: 'bar',
            data: { labels, datasets: [{ label: 'Detections', data: counts, backgroundColor: colors }] },
            options: { plugins: { legend: { display: false } }, scales: { x: { ticks: { color: '#fff' } }, y: { ticks: { color: '#fff' } } } }
        });

        new Chart(document.getElementById('pieChart'), {
            type: 'doughnut',
            data: { labels, datasets: [{ data: counts, backgroundColor: colors }] },
            options: { plugins: { legend: { labels: { color: '#fff' } } } }
        });
    </script>
</body>
</html>
"""

@app.route("/")
def dashboard():
    df = pd.read_csv("detections.csv")

    total_detections = len(df)
    total_frames = df["frame"].nunique()
    unique_objects = df["object"].nunique()
    total_ids = df["id"].nunique()

    obj_counts = df.groupby("object").agg(
        total=("id", "count"),
        unique_ids=("id", "nunique"),
        first_frame=("frame", "min"),
        last_frame=("frame", "max")
    ).reset_index().sort_values("total", ascending=False)

    summary = obj_counts.to_dict(orient="records")
    labels = obj_counts["object"].tolist()
    counts = obj_counts["total"].tolist()

    return render_template_string(HTML,
        total_detections=total_detections,
        total_frames=total_frames,
        unique_objects=unique_objects,
        total_ids=total_ids,
        summary=summary,
        labels=str(labels),
        counts=str(counts)
    )

if __name__ == "__main__":
    print("Dashboard running at http://127.0.0.1:5000")
    app.run(debug=True)