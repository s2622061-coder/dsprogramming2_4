from src.main import weather_label, weather_icon, get_forecast_code


def test_weather_label():
    assert weather_label("100") == "晴れ"
    assert weather_label("300") == "くもり"
    assert weather_label("400") == "雨"


def test_weather_icon():
    assert weather_icon("100") == "☀️"
    assert weather_icon("300") == "☁️"
    assert weather_icon("400") == "🌧️"


def test_forecast_code():
    assert get_forecast_code("014030") == "014100"
    assert get_forecast_code("460040") == "460100"
    assert get_forecast_code("130000") == "130000"
