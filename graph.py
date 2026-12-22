import heapq
import math
import os


def haversine_meters(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Tính khoảng cách đường chim bay giữa 2 tọa độ (lat, lon) theo mét."""
    earth_radius = 6371000.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    )
    return round(2 * earth_radius * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 1)


class Vertex:
    """Đại diện cho một địa điểm / đỉnh trên đồ thị."""

    def __init__(self, vertex_id: str, name: str, x: float, y: float):
        self.id = vertex_id
        self.name = name
        self.x = x
        self.y = y


class Edge:
    """Đại diện cho một tuyến đường / cạnh nối tới đỉnh đích."""

    def __init__(self, target: str, distance: float, traffic_factor: float = 1.0):
        self.target = target
        self.distance = distance
        self.traffic_factor = traffic_factor

    @property
    def weight(self) -> float:
        return self.distance * self.traffic_factor


class Graph:
    """Đồ thị vô hướng có trọng số lưu bằng danh sách kề (adjacency list)."""

    def __init__(self):
        # Bắt đầu hoàn toàn rỗng khi chưa có dữ liệu
        self.vertices: dict[str, Vertex] = {}
        self.adj_list: dict[str, list[Edge]] = {}

    def is_empty(self) -> bool:
        return len(self.vertices) == 0

    def add_vertex(self, vertex_id: str, name: str, x: float, y: float):
        vertex_id = vertex_id.strip()
        name = name.strip()
        if not vertex_id or not name:
            raise ValueError("ID và tên địa điểm không được để trống.")

        if vertex_id in self.vertices:
            self.vertices[vertex_id].name = name
            self.vertices[vertex_id].x = float(x)
            self.vertices[vertex_id].y = float(y)
        else:
            self.vertices[vertex_id] = Vertex(vertex_id, name, float(x), float(y))
            self.adj_list[vertex_id] = []

    def remove_vertex(self, vertex_id: str):
        if vertex_id not in self.vertices:
            return
        del self.vertices[vertex_id]
        del self.adj_list[vertex_id]
        for u in self.adj_list:
            self.adj_list[u] = [e for e in self.adj_list[u] if e.target != vertex_id]

    def add_edge(
        self,
        u: str,
        v: str,
        distance: float | None = None,
        traffic_factor: float = 1.0,
    ):
        u, v = u.strip(), v.strip()
        if u not in self.vertices or v not in self.vertices:
            raise ValueError("Một hoặc cả hai đỉnh chưa tồn tại trong đồ thị.")
        if u == v:
            raise ValueError("Không thể tạo cạnh nối một đỉnh với chính nó.")
        if traffic_factor <= 0:
            raise ValueError("Hệ số tắc đường phải lớn hơn 0.")

        if distance is None or distance <= 0:
            vu, vv = self.vertices[u], self.vertices[v]
            distance = haversine_meters(vu.x, vu.y, vv.x, vv.y)

        self._set_directed_edge(u, v, float(distance), float(traffic_factor))
        self._set_directed_edge(v, u, float(distance), float(traffic_factor))

    def _set_directed_edge(
        self, u: str, v: str, distance: float, traffic_factor: float
    ):
        for edge in self.adj_list[u]:
            if edge.target == v:
                edge.distance = distance
                edge.traffic_factor = traffic_factor
                return
        self.adj_list[u].append(Edge(v, distance, traffic_factor))

    def remove_edge(self, u: str, v: str):
        if u in self.adj_list:
            self.adj_list[u] = [e for e in self.adj_list[u] if e.target != v]
        if v in self.adj_list:
            self.adj_list[v] = [e for e in self.adj_list[v] if e.target != u]

    def update_traffic(self, u: str, v: str, traffic_factor: float):
        if traffic_factor <= 0:
            raise ValueError("Hệ số tắc đường phải lớn hơn 0.")
        if self.is_empty():
            raise ValueError("Đồ thị hiện đang trống, chưa có tuyến đường nào.")

        updated = False
        for edge in self.adj_list.get(u, []):
            if edge.target == v:
                edge.traffic_factor = float(traffic_factor)
                updated = True
        for edge in self.adj_list.get(v, []):
            if edge.target == u:
                edge.traffic_factor = float(traffic_factor)
                updated = True

        if not updated:
            raise ValueError(f"Không có tuyến đường trực tiếp giữa {u} và {v}.")

    def dijkstra(self, start_id: str, end_id: str) -> tuple[float, float, list[str]]:
        """Trả về (tổng_trọng_số, tổng_khoảng_cách_thực, lộ_trình)."""
        if self.is_empty():
            return float("inf"), float("inf"), []
        if start_id not in self.vertices or end_id not in self.vertices:
            return float("inf"), float("inf"), []
        if start_id == end_id:
            return 0.0, 0.0, [start_id]

        costs = {vid: float("inf") for vid in self.vertices}
        real_dists = {vid: float("inf") for vid in self.vertices}
        previous = {vid: None for vid in self.vertices}

        costs[start_id] = 0.0
        real_dists[start_id] = 0.0
        pq = [(0.0, 0.0, start_id)]

        while pq:
            curr_cost, curr_dist, u = heapq.heappop(pq)
            if curr_cost > costs[u]:
                continue
            if u == end_id:
                break

            for edge in self.adj_list.get(u, []):
                v = edge.target
                new_cost = curr_cost + edge.weight
                new_dist = curr_dist + edge.distance
                if new_cost < costs[v]:
                    costs[v] = new_cost
                    real_dists[v] = new_dist
                    previous[v] = u
                    heapq.heappush(pq, (new_cost, new_dist, v))

        if costs[end_id] == float("inf"):
            return float("inf"), float("inf"), []

        path = []
        curr = end_id
        while curr is not None:
            path.append(curr)
            curr = previous[curr]
        path.reverse()
        return costs[end_id], real_dists[end_id], path

    def load_from_file(self, file_path: str):
        """Đọc dữ liệu nếu file tồn tại; nếu chưa có file thì giữ đồ thị rỗng."""
        self.vertices.clear()
        self.adj_list.clear()

        if not file_path or not os.path.exists(file_path):
            return

        mode = None
        with open(file_path, "r", encoding="utf-8") as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith("#"):
                    up = line.upper()
                    if "DINH" in up or "ĐỈNH" in up:
                        mode = "VERTICES"
                    elif "CANH" in up or "CẠNH" in up:
                        mode = "EDGES"
                    continue

                parts = [p.strip() for p in line.split(",")]
                if mode == "VERTICES" and len(parts) >= 4:
                    self.add_vertex(parts[0], parts[1], float(parts[2]), float(parts[3]))
                elif mode == "EDGES" and len(parts) >= 3:
                    factor = float(parts[3]) if len(parts) >= 4 else 1.0
                    self.add_edge(parts[0], parts[1], float(parts[2]), factor)

    def save_to_file(self, file_path: str):
        """Ghi trạng thái hiện tại ra file (kể cả khi đang trống)."""
        folder = os.path.dirname(os.path.abspath(file_path))
        if folder and not os.path.exists(folder):
            os.makedirs(folder, exist_ok=True)

        with open(file_path, "w", encoding="utf-8") as f:
            f.write("# === DANH SACH DINH (id, name, x, y) ===\n")
            for vid, v in self.vertices.items():
                f.write(f"{v.id},{v.name},{v.x},{v.y}\n")

            f.write("\n# === DANH SACH CANH (u, v, distance, traffic_factor) ===\n")
            seen = set()
            for u, edges in self.adj_list.items():
                for e in edges:
                    pair = tuple(sorted([u, e.target]))
                    if pair not in seen:
                        seen.add(pair)
                        f.write(f"{u},{e.target},{e.distance},{e.traffic_factor}\n")

    def to_dict(self) -> dict:
        edges_out = []
        seen = set()
        for u, edges in self.adj_list.items():
            for e in edges:
                pair = tuple(sorted([u, e.target]))
                if pair not in seen:
                    seen.add(pair)
                    edges_out.append({
                        "u": u,
                        "v": e.target,
                        "distance": e.distance,
                        "traffic_factor": e.traffic_factor,
                        "weight": e.weight,
                    })
        return {
            "vertices": [
                {"id": v.id, "name": v.name, "x": v.x, "y": v.y}
                for v in self.vertices.values()
            ],
            "edges": edges_out,
        }