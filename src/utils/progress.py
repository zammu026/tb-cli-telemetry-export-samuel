from rich.progress import (
    Progress, BarColumn, TimeElapsedColumn, TimeRemainingColumn,
    TaskProgressColumn, TextColumn
)
from rich.table import Column

def make_progress() -> Progress:
    # Columna izquierda fija (con elipsis), barra en columna separada que ocupa el resto.
    return Progress(
        TextColumn(
            "{task.description}",
            table_column=Column(ratio=3, no_wrap=True, overflow="ellipsis", justify="left"),
        ),
        BarColumn(
            table_column=Column(ratio=2, justify="right"),
            bar_width=None,  # usa el ancho disponible (estable con expand=True)
        ),
        TaskProgressColumn(table_column=Column(justify="right")),
        TimeElapsedColumn(table_column=Column(justify="right")),
        TimeRemainingColumn(table_column=Column(justify="right")),
        expand=True,
        refresh_per_second=8,
    )
