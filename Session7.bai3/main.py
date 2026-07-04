# Phần 1: Báo cáo phân tích và thiết kế giải pháp
# 1. Phân tích bài toán (I/O)
# Input Schema (Đầu vào): Dữ liệu người dùng gửi lên thông qua body của request (JSON) sẽ gồm 2 trường chính:
# product_id (số nguyên): ID của sản phẩm muốn mua.
# quantity (số nguyên): Số lượng sản phẩm muốn đặt.
# Kết quả mong đợi khi thành công (Success):
# HTTP Status Code: 201 Created.
# Response Body: Trả về thông tin đơn hàng vừa được tạo (bao gồm order_id, product_id, quantity, và trạng thái thành công).
# Hệ thống: Số lượng stock của sản phẩm trong products_db bị trừ đi tương ứng, và một bản ghi mới được thêm vào orders_db.
# Kết quả mong đợi khi thất bại (Failure / Edge Cases):
# Nếu quantity <= 0: Trả về mã lỗi 400 Bad Request kèm thông báo "Số lượng mua phải lớn hơn 0".
# Nếu không tìm thấy product_id: Trả về mã lỗi 404 Not Found kèm thông báo "Sản phẩm không tồn tại".
# Nếu quantity > stock: Trả về mã lỗi 400 Bad Request kèm thông báo "Sản phẩm không đủ số lượng trong kho".
# 2. Thiết kế các bước xử lý (Flow xử lý)
# Quy trình xử lý tuần tự của API POST /orders như sau:
# Tiếp nhận Request: Lấy dữ liệu product_id và quantity từ payload.
# Validate Bẫy 2 (Số lượng âm/zero): Kiểm tra quantity > 0. Nếu sai, raise HTTPException (Status 400).
# Truy vấn Sản phẩm: Tìm kiếm sản phẩm trong products_db dựa vào product_id.
# Nếu không tìm thấy, raise HTTPException (Status 404).
# Validate Bẫy 1 (Out of Stock): Kiểm tra quantity <= product["stock"].
# Nếu sai, raise HTTPException (Status 400).
# Cập nhật tồn kho: Thực hiện phép tính product["stock"] -= quantity.
# Tạo đơn hàng: Tạo một dictionary chứa thông tin đơn hàng mới (tự động tạo order_id giả lập) và lưu vào orders_db.
# Phản hồi (Response): Trả về HTTP Status 201 Created cùng thông tin đơn hàng vừa tạo.

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI()

products_db = [
    {"id": 101, "name": "Bàn phím cơ", "stock": 5, "price": 1200000.0},
    {"id": 102, "name": "Chuột Gaming", "stock": 2, "price": 600000.0}
]
orders_db = []

class OrderRequest(BaseModel):
    product_id: int
    quantity: int

@app.post("/orders", status_code=status.HTTP_201_CREATED)
def create_order(order: OrderRequest):
    if order.quantity <= 0:
        raise HTTPException(status_code=400, detail="Số lượng mua phải lớn hơn 0")
    
    product = next((p for p in products_db if p["id"] == order.product_id), None)
    
    if not product:
        raise HTTPException(status_code=404, detail="Sản phẩm không tồn tại")
        
    if order.quantity > product["stock"]:
        raise HTTPException(status_code=400, detail="Sản phẩm không đủ số lượng trong kho")
        
    product["stock"] -= order.quantity
    
    new_order = {
        "order_id": len(orders_db) + 1,
        "product_id": order.product_id,
        "quantity": order.quantity
    }
    orders_db.append(new_order)
    
    return {"message": "Tạo đơn hàng thành công", "order": new_order}