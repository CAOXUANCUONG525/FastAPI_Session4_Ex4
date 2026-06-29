"""
======================================================================
PHẦN 1 & 2: BÁO CÁO PHÂN TÍCH, SO SÁNH VÀ LỰA CHỌN
======================================================================
1. Input / Output:
   - Input: JSON học viên (full_name >= 3 ký tự; email chuẩn; age, course, phone).
   - Output: Thành công (201 OK + data kèm ID); Thất bại (400/422 + báo lỗi).

2. Đề xuất giải pháp, so sánh & Lựa chọn:
   - GP1: Dùng dict + câu lệnh if-else thủ công để check điều kiện chuỗi và email.
   - GP2: Dùng Pydantic Model (BaseModel, Field, EmailStr) để tự động validate.

   * Bảng so sánh :
   -------------------------------------------------------------------

   | Tiêu chí                     | GP1: Thủ công (If-Else) | GP2: Pydantic Model |
   -------------------------------------------------------------------

   | Độ dễ hiểu                   | Thấp (Rối mắt vì rẽ nhánh)| Cao (Chuẩn hóa OOP) |
   | Số lượng code cần viết       | Nhiều                   | Rất ít              |
   | Khả năng kiểm soát lỗi       | Dễ sót lỗi kiểu dữ liệu | Tuyệt đối, tự động  |
   | Độ rõ ràng của cấu trúc data | Kém (Dạng dict động)    | Rất rõ ràng (Class) |
   -------------------------------------------------------------------

   - Chốt lựa chọn: Chọn Giải pháp 2 (Pydantic Model). 
   - Lý do: Là Best Practice của FastAPI, tự động bắt gọn Bẫy 1 (thiếu trường) 
     và Bẫy 2 (sai định dạng email). Giúp tách biệt dữ liệu với logic nghiệp vụ.

3. Các bước xử lý:
   - Bước 1: Pydantic tự động validate cấu trúc JSON đầu vào (Bẫy 1, Bẫy 2).
   - Bước 2: Kiểm tra email trùng trong database (Bẫy 3). Nếu trùng ném lỗi 400.
   - Bước 3: Thêm học viên mới, cấp ID tự động và trả về kết quả 210 Created.
======================================================================
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, EmailStr


app = FastAPI()


students_db = [
    {
        "id": 1,
        "full_name": "Tran Thi Binh",
        "email": "existing@gmail.com",
        "age": 22,
        "course": "java",
        "phone": "0912345678"
    }
]

# Định nghĩa cấu trúc học viên bằng Pydantic Model để tự động validate dữ liệu
class StudentCreate(BaseModel):
    # full_name là bắt buộc, không trống, độ dài tối thiểu là 3
    full_name: str = Field(..., min_length=3, description="Họ tên không được để trống và từ 3 ký tự trở lên")
    
    #  email bắt buộc và phải đúng định dạng email nhờ kiểu EmailStr
    email: EmailStr 
    
    age: int
    course: str
    phone: str

@app.post("/students")
def create_student(student_data: StudentCreate):
    # Lấy email từ request body chuyển sang dạng chữ thường để so sánh chính xác
    input_email = student_data.email.lower()
    
    # Kiểm tra xem email đã tồn tại trong hệ thống (database) chưa
    email_exists = any(s["email"].lower() == input_email for s in students_db)
    if email_exists:
        raise HTTPException(status_code=400, detail="Email đã tồn tại trong hệ thống")
        
    # Tạo object học viên mới với ID tự tăng
    new_id = len(students_db) + 1
    new_student = {
        "id": new_id,
        "full_name": student_data.full_name,
        "email": student_data.email,
        "age": student_data.age,
        "course": student_data.course,
        "phone": student_data.phone
    }
    
    # Thêm vào database giả lập
    students_db.append(new_student)
    
    # Trả về kết quả đúng cấu trúc quen thuộc của bạn: gồm message và data
    return {
        "message": "Thêm học viên thành công",
        "data": new_student
    }