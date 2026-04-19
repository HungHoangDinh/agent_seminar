import json

from langgraph.types import interrupt
from config import settings
from state import (
    FlightSearchState,
    ValidationResult,
    FlightInfo,
    BestFlightResult,
    ResponseFormat,
)

from langchain_google_genai import ChatGoogleGenerativeAI

llm = ChatGoogleGenerativeAI(
    model=settings.LLM_CHAT_MODEL,
    api_key=settings.LLM_API_KEY,
    temperature=0.7,
)

DATA_PATH = "langgraph_and_agent_orchestration/data/datas.json"


# ===== VALIDATE NODE =====


def validate_node(state: FlightSearchState) -> FlightSearchState:
    try:
        user_input = state.get("user_input", "").strip()

        if not user_input:
            return {
                **state,
                "is_valid": False,
                "final_answer": "Bạn chưa nhập thông tin. Vui lòng nhập yêu cầu tìm chuyến bay.",
            }

        structured_llm = llm.with_structured_output(ValidationResult)
        prompt = f"""Determine if the following user input is related to flight search, flight booking, or air travel in general.
Examples of valid: tìm chuyến bay, đặt vé máy bay, flight from Hanoi to HCM, giá vé, cheapest flight.
Examples of invalid: thời tiết, nấu ăn, phim ảnh, coding, math.

User input: "{user_input}" """

        result = structured_llm.invoke(prompt)

        if not result.is_flight_related:
            return {
                **state,
                "is_valid": False,
                "final_answer": "Xin lỗi, tôi chỉ hỗ trợ tìm kiếm và đặt chuyến bay. Vui lòng nhập yêu cầu liên quan đến chuyến bay.",
            }

        messages = state.get("messages", [])
        messages.append({"role": "user", "content": user_input})

        return {
            **state,
            "is_valid": True,
            "messages": messages,
        }

    except Exception as e:
        print(f"Error in validate_node: {e}")
        return {
            **state,
            "is_valid": False,
            "is_error": True,
            "final_answer": "Đã có lỗi xảy ra trong quá trình xử lý, vui lòng thử lại.",
        }


# ===== PARSE NODE =====


def parse_node(state: FlightSearchState) -> FlightSearchState:
    try:
        messages = state.get("messages", [])
        structured_llm = llm.with_structured_output(FlightInfo)
        prompt = f"""Extract flight search information from the following messages between user and agent.
If a field is not mentioned, return null for that field.

Messages: "{json.dumps(messages, indent=4, ensure_ascii=True)}" """

        result = structured_llm.invoke(prompt)

        return {
            **state,
            "origin": result.origin,
            "destination": result.destination,
            "departure_date": result.departure_date,
            "return_date": result.return_date,
            "passengers": result.passengers,
        }

    except Exception as e:
        print(f"Error in parse_node: {e}")
        return {
            **state,
            "origin": None,
            "destination": None,
            "departure_date": None,
            "return_date": None,
            "passengers": None,
            "is_error": True,
            "final_answer": "Đã có lỗi xảy ra trong quá trình xử lý, vui lòng thử lại.",
        }


# ===== CHECK MISSING INFO NODE =====


def check_missing_info_node(state: FlightSearchState) -> FlightSearchState:
    try:
        required_fields = ["origin", "destination", "departure_date"]
        field_labels = {
            "origin": "điểm khởi hành",
            "destination": "điểm đến",
            "departure_date": "ngày đi",
        }

        missing = []
        for field in required_fields:
            if not state.get(field):
                missing.append(field)

        if missing:
            return {
                **state,
                "missing_fields": missing,
                "need_more_info": True,
            }

        return {
            **state,
            "missing_fields": [],
            "need_more_info": False,
            "final_answer": None,
        }

    except Exception as e:
        print(f"Error in check_missing_info_node: {e}")
        return {
            **state,
            "missing_fields": [],
            "need_more_info": False,
            "final_answer": "Lỗi khi kiểm tra thông tin, vui lòng thử lại.",
            "is_error": True,
        }


# ===== ASK USER NODE =====


def ask_user_node(state: FlightSearchState) -> FlightSearchState:
    missing = state.get("missing_fields", [])
    field_map = {
        "origin": "điểm đi",
        "destination": "điểm đến",
        "departure_date": "ngày đi",
    }
    missing_text = ", ".join(field_map.get(f, f) for f in missing)

    prompt = f"""You are a friendly flight search assistant. The user wants to search for flights but is missing the following required information: {missing_text}.
Write a natural, polite question in Vietnamese asking the user to provide the missing details.
Return ONLY the question, nothing else."""

    response = llm.invoke(prompt)
    question = response.content[0]["text"] if isinstance(response.content, list) else response.content

    answer = interrupt(question)

    if not answer:
        return {
            **state,
            "is_error": True,
            "final_answer": "Bạn chưa trả lời câu hỏi. Vui lòng cung cấp thông tin để tôi có thể giúp bạn tìm chuyến bay.",
        }

    messages = state.get("messages", [])
    messages.append({"role": "assistant", "content": question})
    messages.append({"role": "user", "content": answer})

    return {
        **state,
        "messages": messages,
    }


# ===== SEARCH FLIGHT NODE =====


def search_flight_node(state: FlightSearchState) -> FlightSearchState:
    try:
        origin = state.get("origin", "").strip().lower()
        destination = state.get("destination", "").strip().lower()
        departure_date = state.get("departure_date", "")

        with open(DATA_PATH, encoding="utf-8") as f:
            all_flights = json.load(f)

        results = []
        for flight in all_flights:
            flight_origin = flight["origin"].lower().strip()
            flight_dest = flight["destination"].lower().strip()

            match_origin = origin in flight_origin or flight_origin in origin
            match_dest = destination in flight_dest or flight_dest in destination
            match_date = not departure_date or flight["departure_date"] == departure_date

            if match_origin and match_dest and match_date:
                results.append(flight)

        if not results:
            return {
                **state,
                "flight_results": [],
                "final_answer": f"Không tìm thấy chuyến bay từ {origin} đến {destination} ngày {departure_date}.",
            }

        return {
            **state,
            "flight_results": results,
        }

    except FileNotFoundError:
        return {
            **state,
            "flight_results": [],
            "is_error": True,
            "final_answer": "Không tìm thấy dữ liệu chuyến bay. Vui lòng thử lại sau.",
        }
    except Exception as e:
        print(f"Error in search_flight_node: {e}")
        return {
            **state,
            "flight_results": [],
            "is_error": True,
            "final_answer": "Lỗi khi tìm kiếm chuyến bay, vui lòng thử lại.",
        }


# ===== SELECT BEST FLIGHT NODE =====


def select_best_flight_node(state: FlightSearchState) -> FlightSearchState:
    try:
        flights = state.get("flight_results", [])

        if not flights:
            return {
                **state,
                "best_flight": None,
                "final_answer": "Không có chuyến bay nào để chọn.",
            }

        prompt = f"""You are a flight recommendation assistant. Given the following flight results, select the BEST flight considering a balance of price, departure time, and airline reputation.
If flights have similar prices, prefer earlier departure time and better airline (Vietnam Airlines > Bamboo Airways > Vietjet Air).

Flight results:
{json.dumps(flights, ensure_ascii=False, indent=2)}"""

        structured_llm = llm.with_structured_output(BestFlightResult)
        result = structured_llm.invoke(prompt)

        best = next((f for f in flights if f["flight_id"] == result.flight_id), None)

        if not best:
            best = min(flights, key=lambda x: x["price"])

        return {
            **state,
            "best_flight": best,
        }

    except Exception as e:
        print(f"Error in select_best_flight_node: {e}")
        best = min(state.get("flight_results", []), key=lambda x: x["price"])
        return {
            **state,
            "best_flight": best,
        }


# ===== RESPONSE NODE =====


def response_node(state: FlightSearchState) -> FlightSearchState:
    try:
        flight_results = state.get("flight_results", [])
        best_flight = state.get("best_flight")
        final_answer = state.get("final_answer")
        messages = state.get("messages", [])

        history = "\n".join(
            f"{m['role']}: {m['content']}" for m in messages[-6:]
        ) if messages else "No previous messages."

        if final_answer:
            prompt = f"""You are a friendly flight search assistant. Given the conversation history and a draft response, rewrite the response to be natural, polite, and contextually appropriate in Vietnamese.
Keep all important details and make sure it flows naturally with the conversation.

Conversation history:
{history}

Draft response to rewrite: {final_answer}"""
        else:
            prompt = f"""You are a friendly flight search assistant. Given the conversation history and flight results, write a natural Vietnamese response summarizing the best flight recommendation.
Include: airline, route, date, time, price, and why this is the best choice. Be conversational and contextually appropriate.

Conversation history:
{history}

Flight results found: {len(flight_results)} flights
Best flight: {json.dumps(best_flight, ensure_ascii=False) if best_flight else "None"}"""

        structured_llm = llm.with_structured_output(ResponseFormat)
        result = structured_llm.invoke(prompt)
        answer = result.response

        new_messages = messages + [
            {"role": "assistant", "content": answer}
        ]

        return {
            **state,
            "final_answer": answer,
            "messages": new_messages,
        }

    except Exception as e:
        print(f"Error in response_node: {e}")
        messages = state.get("messages", [])
        best_flight = state.get("best_flight")
        final_answer = state.get("final_answer")

        if best_flight:
            price = f"{best_flight['price']:,}đ"
            answer = f"Tôi đề xuất chuyến {best_flight['flight_id']} ({best_flight['airline']}), {best_flight['origin']} → {best_flight['destination']}, ngày {best_flight['departure_date']} lúc {best_flight['departure_time']}, giá {price}."
        elif final_answer:
            answer = final_answer
        else:
            answer = "Đã có lỗi xảy ra. Vui lòng thử lại."

        new_messages = (messages if messages else []) + [
            {"role": "assistant", "content": answer}
        ]

        return {
            **state,
            "final_answer": answer,
            "messages": new_messages,
        }
