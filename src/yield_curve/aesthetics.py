import sys
import time
from typing import Optional, List, Tuple
from enum import Enum
from datetime import datetime
import shutil


class Colors:
    SAKURA = '\033[95m'      # Pink like cherry blossoms
    SORA = '\033[94m'         # Sky blue
    MIDORI = '\033[92m'       # Green like bamboo
    YAMABUKI = '\033[93m'     # Golden yellow
    AKA = '\033[91m'          # Red like torii gates
    MURASAKI = '\033[35m'     # Purple like wisteria
    MIZU = '\033[96m'         # Cyan like water
    SHIROI = '\033[97m'       # White
    KURO = '\033[90m'         # Gray/Black
    BOLD = '\033[1m'
    DIM = '\033[2m'
    ITALIC = '\033[3m'
    UNDERLINE = '\033[4m'
    RESET = '\033[0m'


class Symbols:
    # Japanese-inspired symbols
    SAKURA = '🌸'
    MOUNT_FUJI = '🗻'
    WAVE = '🌊'
    BAMBOO = '🎋'
    TORII = '⛩️'
    SUN = '☀️'
    MOON = '🌙'
    STAR = '✦'
    DOT = '・'
    CIRCLE = '○'
    FILLED_CIRCLE = '●'
    TRIANGLE = '▲'
    DIAMOND = '◆'
    SQUARE = '■'
    EMPTY_SQUARE = '□'
    
    # Progress indicators
    PROGRESS_EMPTY = '○'
    PROGRESS_FILLED = '●'
    PROGRESS_CURRENT = '◉'
    
    # Status indicators
    SUCCESS = '✓'
    ERROR = '✗'
    WARNING = '⚠'
    INFO = 'ℹ'
    ARROW = '→'
    DOUBLE_ARROW = '⇒'
    
    # Box drawing
    H_LINE = '─'
    V_LINE = '│'
    TOP_LEFT = '┌'
    TOP_RIGHT = '┐'
    BOTTOM_LEFT = '└'
    BOTTOM_RIGHT = '┘'
    T_DOWN = '┬'
    T_UP = '┴'
    T_RIGHT = '├'
    T_LEFT = '┤'
    CROSS = '┼'
    
    # Decorative
    WAVE_LINE = '～'
    KATANA = '⚔'
    FAN = '🏮'


class ZenProgress:
    def __init__(self, total: int, description: str = "", width: int = 40):
        self.total = total
        self.current = 0
        self.description = description
        self.width = width
        self.start_time = time.time()
        
    def update(self, increment: int = 1, status: str = ""):
        self.current = min(self.current + increment, self.total)
        self._render(status)
        
    def _render(self, status: str = ""):
        if self.total == 0:
            percent = 100
        else:
            percent = (self.current / self.total) * 100
            
        filled = int(self.width * self.current / max(self.total, 1))
        empty = self.width - filled
        
        # Create progress bar with Japanese aesthetic
        bar = (
            f"{Colors.SAKURA}{Symbols.PROGRESS_FILLED * filled}"
            f"{Colors.KURO}{Symbols.PROGRESS_EMPTY * empty}{Colors.RESET}"
        )
        
        elapsed = time.time() - self.start_time
        if self.current > 0:
            eta = (elapsed / self.current) * (self.total - self.current)
            eta_str = f"{int(eta)}s" if eta < 60 else f"{int(eta/60)}m"
        else:
            eta_str = "---"
            
        # Build status line
        line = (
            f"\r{Colors.MIZU}[{Colors.RESET}{bar}{Colors.MIZU}]{Colors.RESET} "
            f"{Colors.YAMABUKI}{percent:5.1f}%{Colors.RESET} "
            f"{Colors.DIM}[{self.current}/{self.total}]{Colors.RESET} "
            f"{Colors.MIDORI}ETA: {eta_str}{Colors.RESET}"
        )
        
        if status:
            line += f" {Colors.ITALIC}{status}{Colors.RESET}"
            
        sys.stdout.write(line)
        sys.stdout.flush()
        
        if self.current >= self.total:
            print()  # New line when complete
            
            
class AestheticOutput:
    @staticmethod
    def get_terminal_width() -> int:
        return shutil.get_terminal_size().columns
    
    @staticmethod
    def center_text(text: str, width: Optional[int] = None) -> str:
        if width is None:
            width = AestheticOutput.get_terminal_width()
        return text.center(width)
    
    @staticmethod
    def create_banner(title: str, subtitle: Optional[str] = None, style: str = "zen"):
        width = min(80, AestheticOutput.get_terminal_width())
        
        if style == "zen":
            # Minimalist Zen style
            print()
            print(f"{Colors.SAKURA}{Symbols.WAVE_LINE * width}{Colors.RESET}")
            print(f"{Colors.BOLD}{Colors.SHIROI}{AestheticOutput.center_text(title, width)}{Colors.RESET}")
            if subtitle:
                print(f"{Colors.DIM}{AestheticOutput.center_text(subtitle, width)}{Colors.RESET}")
            print(f"{Colors.SAKURA}{Symbols.WAVE_LINE * width}{Colors.RESET}")
            print()
            
        elif style == "mount_fuji":
            # Mount Fuji inspired header
            print()
            peak = f"{Symbols.MOUNT_FUJI} {title} {Symbols.MOUNT_FUJI}"
            print(f"{Colors.SORA}{AestheticOutput.center_text(peak, width)}{Colors.RESET}")
            print(f"{Colors.KURO}{AestheticOutput.center_text('─' * (len(title) + 6), width)}{Colors.RESET}")
            if subtitle:
                print(f"{Colors.DIM}{AestheticOutput.center_text(subtitle, width)}{Colors.RESET}")
            print()
            
        elif style == "sakura":
            # Cherry blossom theme
            print()
            border = f"{Symbols.SAKURA} " * (width // 3)
            print(f"{Colors.SAKURA}{border}{Colors.RESET}")
            print(f"{Colors.BOLD}{Colors.MURASAKI}{AestheticOutput.center_text(title, width)}{Colors.RESET}")
            if subtitle:
                print(f"{Colors.ITALIC}{AestheticOutput.center_text(subtitle, width)}{Colors.RESET}")
            print(f"{Colors.SAKURA}{border}{Colors.RESET}")
            print()
            
    @staticmethod
    def create_section(title: str, style: str = "simple"):
        width = min(80, AestheticOutput.get_terminal_width())
        
        if style == "simple":
            print(f"\n{Colors.MIZU}{Symbols.DOUBLE_ARROW} {Colors.BOLD}{title}{Colors.RESET}")
            print(f"{Colors.DIM}{'─' * (len(title) + 3)}{Colors.RESET}")
            
        elif style == "box":
            title_with_padding = f" {title} "
            top = f"{Symbols.TOP_LEFT}{'─' * len(title_with_padding)}{Symbols.TOP_RIGHT}"
            middle = f"{Symbols.V_LINE}{title_with_padding}{Symbols.V_LINE}"
            bottom = f"{Symbols.BOTTOM_LEFT}{'─' * len(title_with_padding)}{Symbols.BOTTOM_RIGHT}"
            print(f"\n{Colors.YAMABUKI}{top}")
            print(middle)
            print(f"{bottom}{Colors.RESET}")
            
    @staticmethod
    def print_status(message: str, status: str = "info", indent: int = 2):
        indent_str = " " * indent
        
        if status == "success":
            symbol = f"{Colors.MIDORI}{Symbols.SUCCESS}{Colors.RESET}"
        elif status == "error":
            symbol = f"{Colors.AKA}{Symbols.ERROR}{Colors.RESET}"
        elif status == "warning":
            symbol = f"{Colors.YAMABUKI}{Symbols.WARNING}{Colors.RESET}"
        elif status == "processing":
            symbol = f"{Colors.SORA}{Symbols.CIRCLE}{Colors.RESET}"
        else:  # info
            symbol = f"{Colors.MIZU}{Symbols.DOT}{Colors.RESET}"
            
        print(f"{indent_str}{symbol} {message}")
        
    @staticmethod
    def print_stats(stats: dict, title: str = "Statistics"):
        width = min(60, AestheticOutput.get_terminal_width())
        
        print(f"\n{Colors.MURASAKI}{'═' * width}{Colors.RESET}")
        print(f"{Colors.BOLD}{title.center(width)}{Colors.RESET}")
        print(f"{Colors.MURASAKI}{'─' * width}{Colors.RESET}")
        
        for key, value in stats.items():
            formatted_key = key.replace('_', ' ').title()
            if isinstance(value, float):
                value_str = f"{value:,.2f}"
            elif isinstance(value, int):
                value_str = f"{value:,}"
            else:
                value_str = str(value)
                
            dots = '.' * (width - len(formatted_key) - len(value_str) - 4)
            print(f"  {Colors.SHIROI}{formatted_key}{Colors.RESET} "
                  f"{Colors.DIM}{dots}{Colors.RESET} "
                  f"{Colors.YAMABUKI}{value_str}{Colors.RESET}")
                  
        print(f"{Colors.MURASAKI}{'═' * width}{Colors.RESET}\n")
        
    @staticmethod
    def create_completion_message(success: bool = True):
        width = min(80, AestheticOutput.get_terminal_width())
        
        if success:
            # Success with cherry blossoms
            print()
            print(f"{Colors.SAKURA}{'～' * width}{Colors.RESET}")
            message = f"{Symbols.SAKURA} Pipeline Completed Successfully {Symbols.SAKURA}"
            print(f"{Colors.MIDORI}{Colors.BOLD}{AestheticOutput.center_text(message, width)}{Colors.RESET}")
            
            # Add haiku-like message
            haiku = [
                "Data flows like water",
                "Through pipes of code and logic",
                "Clean yields emerge now"
            ]
            print()
            for line in haiku:
                print(f"{Colors.ITALIC}{Colors.DIM}{AestheticOutput.center_text(line, width)}{Colors.RESET}")
            
            print(f"{Colors.SAKURA}{'～' * width}{Colors.RESET}")
            
        else:
            # Error with dramatic effect
            print()
            print(f"{Colors.AKA}{'!' * width}{Colors.RESET}")
            message = f"{Symbols.ERROR} Pipeline Failed {Symbols.ERROR}"
            print(f"{Colors.AKA}{Colors.BOLD}{AestheticOutput.center_text(message, width)}{Colors.RESET}")
            print(f"{Colors.AKA}{'!' * width}{Colors.RESET}")
            
    @staticmethod
    def print_tree(items: List[Tuple[str, str]], title: str = "File Structure"):
        print(f"\n{Colors.MIDORI}{Colors.BOLD}{title}:{Colors.RESET}")
        print(f"{Colors.DIM}{'─' * 40}{Colors.RESET}")
        
        for i, (name, desc) in enumerate(items):
            is_last = i == len(items) - 1
            branch = "└──" if is_last else "├──"
            print(f"  {Colors.KURO}{branch}{Colors.RESET} {Colors.SHIROI}{name}{Colors.RESET}")
            if desc:
                continuation = "   " if is_last else "│  "
                print(f"  {Colors.KURO}{continuation}{Colors.RESET} {Colors.DIM}{desc}{Colors.RESET}")