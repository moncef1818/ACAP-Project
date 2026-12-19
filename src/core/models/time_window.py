from dataclasses import dataclass


@dataclass
class TimeWindow:
    open: int
    close: int

    def __post_inti__(self):
        if not (0 <= self.open < 1440):
            raise ValueError("Invalid opening time.")

        if not (0 <= self.close < 1440):
            raise ValueError("Invalid closing time.")

        if self.close < self.open :
            raise ValueError("Closing time cannot precede opening time.")



    @classmethod
    def to_minutes(hours: int,minutes: int) -> int:
        if not (0 <= hours <= 24 and 0 <= minutes <= 59):
            raise ValueError("Invalid time.")

        return hours*60 + minutes

    @classmethod
    def format_time(total_minutes:int) -> int:
        if not (0 <= total_minutes <= 1440):
            raise ValueError("Invalid time.")

        if total_minutes == 1440:
            return "24:00"
        
        hours = total_minutes // 60
        minutes = total_minutes % 60

        return f"{hours:02d}:{minutes:02d}"



        
        
        