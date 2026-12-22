import os
from flask import Flask, render_template, request, jsonify
from graph import Graph

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data_real.txt")

app = Flask(__name__)
graph = Graph()


def init_seed_data():
    """Khởi tạo 10 địa điểm thật tại Quận 8 (tọa độ GPS chuẩn) nếu chưa có file."""
    seed_vertices = [
        ("1", "STU (ĐH Công nghệ Sài Gòn)", 10.73802, 106.67785),
        ("2", "TTTM ParcMall Q8", 10.74055, 106.68080),
        ("3", "Bệnh viện Quận 8 (Chánh Hưng)", 10.74210, 106.68520),
        ("4", "Nhà thờ Nam Hải", 10.73540, 106.68150),
        ("5", "KAWASAKI Max", 10.73480, 106.67690),
        ("6", "Quận ủy Quận 8", 10.73620, 106.68780),
        ("7", "Cao đẳng BK Nam Sài Gòn", 10.73790, 106.67410),
        ("8", "Cầu Chánh Hưng", 10.74450, 106.68240),
        ("9", "Công viên Tạ Quang Bửu", 10.73680, 106.67740),
        ("10", "Karaoke Bảo Ngọc", 10.73850, 106.68290),
    ]
    for vid, name, lat, lon in seed_vertices:
        graph.add_vertex(vid, name, lat, lon)

    seed_edges = [
        ("7", "1"), ("1", "2"), ("2", "3"), ("1", "9"),
        ("9", "5"), ("5", "4"), ("2", "10"), ("10", "4"),
        ("2", "8"), ("4", "6"), ("3", "6"),
    ]
    for u, v in seed_edges:
        graph.add_edge(u, v)  # Tự động tính khoảng cách thực (mét) theo GPS

    graph.save_to_file(DATA_FILE)


if os.path.exists(DATA_FILE):
    graph.load_from_file(DATA_FILE)
else:
    init_seed_data()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/graph", methods=["GET"])
def get_graph():
    return jsonify(graph.to_dict())


@app.route("/api/vertex", methods=["POST"])
def add_vertex():
    data = request.json
    vid = str(data.get("id", "")).strip()
    name = str(data.get("name", "")).strip()
    lat = float(data["lat"])
    lon = float(data["lon"])
    if not vid or not name:
        return jsonify({"error": "Thiếu ID hoặc tên địa điểm"}), 400
    graph.add_vertex(vid, name, lat, lon)
    return jsonify(graph.to_dict())


@app.route("/api/vertex/<vid>", methods=["DELETE"])
def delete_vertex(vid):
    graph.remove_vertex(vid)
    return jsonify(graph.to_dict())


@app.route("/api/edge", methods=["POST"])
def add_edge():
    data = request.json
    u = str(data.get("u", "")).strip()
    v = str(data.get("v", "")).strip()
    dist_raw = data.get("distance")
    distance = float(dist_raw) if dist_raw not in (None, "", 0) else None
    factor = float(data.get("traffic_factor", 1.0))
    try:
        graph.add_edge(u, v, distance, factor)
        return jsonify(graph.to_dict())
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/edge", methods=["DELETE"])
def delete_edge():
    data = request.json
    graph.remove_edge(str(data["u"]), str(data["v"]))
    return jsonify(graph.to_dict())


@app.route("/api/traffic", methods=["POST"])
def update_traffic():
    data = request.json
    try:
        graph.update_traffic(str(data["u"]), str(data["v"]), float(data["traffic_factor"]))
        return jsonify(graph.to_dict())
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/shortest-path", methods=["GET"])
def shortest_path():
    start = request.args.get("start", "")
    end = request.args.get("end", "")
    cost, total_dist, path = graph.dijkstra(start, end)
    if not path or cost == float("inf"):
        return jsonify({"found": False, "path": [], "cost": None, "distance": None})
    return jsonify({
        "found": True,
        "path": path,
        "cost": round(cost, 1),
        "distance": round(total_dist, 1),
    })


@app.route("/api/save", methods=["POST"])
def save_data():
    graph.save_to_file(DATA_FILE)
    return jsonify({"message": f"Đã lưu {len(graph.vertices)} địa điểm vào data_real.txt"})


@app.route("/api/reload", methods=["POST"])
def reload_data():
    graph.load_from_file(DATA_FILE)
    return jsonify(graph.to_dict())


if __name__ == "__main__":
    app.run(debug=True, port=5000)