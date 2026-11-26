from datetime import datetime


# devolve um date
def parse_data(txt):
    txt = txt.strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(txt, fmt).date()
        except ValueError:
            pass
    raise ValueError(f"Data inválida: '{txt}'. Use AAAA-MM-DD ou DD/MM/AAAA.")

# aceita data com ou sem hora e devolve um datetime
def parse_datahora(txt):
    txt = txt.strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M"):
        try:
            return datetime.strptime(txt, fmt)
        except ValueError:
            pass
    d = parse_data(txt)
    return datetime(d.year, d.month, d.day)

# formata um número
def moeda(v):
    return "R$ " + f"{float(v):.2f}".replace(".", ",")