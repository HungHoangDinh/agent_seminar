# TRUYỀN NGHỀ AI AGENT

## BUỔI 1: TƯ DUY AGENT & CÁNH TAY CÔNG CỤ

**Mục tiêu**
- Hiểu Agent là gì
- Hiểu vai trò của Tool
- Xây dựng AI Agent cơ bản bằng LangChain

**1. LLM và AI Agent**
- Định nghĩa và hạn chế của LLM
- AI Agent là gì
- Giải pháp của AI Agent là gì
- Các thành phần của một Agent
- Cơ chế phía sau của AI Agent là gì

**2. LangChain & LangGraph**
- Giới thiệu về ưu điểm, những gì mà LangChain và LangGraph hỗ trợ

**3. Giải thích từng thành phần**

a. **LLM (Brain)**
- Reasoning
- Hiểu task
- Cách khởi tạo LLM với LangChain

b. **Tools**
- Search (Google)
- API (CRM, Calendar, Email)
- Calculator
- Các thành phần của Tool trong LangChain, viết Tool thế nào cho chính xác (Pydantic Input/Output, handle lỗi, viết Description, hướng dẫn xử lý lỗi,...)
- Demo viết Tool trong LangChain
- Tích hợp Tool vào bộ não LLM

c. **Memory**
- Short-term (Conversation)
- Long-term (RAG)
- Chỉ tập trung vào Short-term Memory

d. **Control Loop (ReAct)**
- Thought → Action → Observation → Lặp

**4. Demo về Agent**

---

## BUỔI 2: ĐIỀU PHỐI (ORCHESTRATION) & MULTI-AGENT

**Mục tiêu**
- Thiết kế hệ thống Agent bằng LangGraph
- Tìm hiểu một vài Flow Agent phổ biến

**1. Vấn đề của Single Agent**
- Blackbox
- Overload
- Không kiểm soát: vòng lặp vô tận, không có stop condition

**2. LangGraph**
- Kiểm soát Agent như một Workflows
- Xây dựng sơ đồ tư duy (Graph) cho Agent: Nodes & Edges
- Quản lý trạng thái (State Management): Cách Agent ghi nhớ dữ liệu xuyên suốt luồng chạy

**3. Human-in-the-loop & Safety**
- Thiết kế điểm dừng (Breakpoints) cho các tác vụ quan trọng
- Lưu trữ trạng thái (Persistence) để hệ thống có thể chạy tiếp sau khi lỗi

**4. Multi-Agent Systems**
- Chia nhỏ nhiệm vụ: Agent viết code, Agent kiểm thử, Agent phê duyệt
- Cách các Agent giao tiếp và chuyển giao công việc cho nhau

**5. Lưu ý khi tạo LangGraph Agent**
- Kiểm soát điều kiện
- Kiểm soát vòng lặp
- Kiểm soát lỗi
