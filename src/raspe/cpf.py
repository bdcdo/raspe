"""O CPF nos textos que as fontes publicam sem tirá-lo."""

import re

# Onze dígitos, com ou sem a pontuação do CPF, que o texto livre traz de muitas formas (123.456.789/09).
_CPF = re.compile(r"(?<!\d)\d{3}[.\s]?\d{3}[.\s]?\d{3}[-./\s]{0,3}\d{2}(?!\d)")
_CPF_PONTUADO = re.compile(r"\d{3}\.\d{3}\.\d{3}-\d{2}")


def e_cpf(trecho: str) -> bool:
    """Diz se o trecho é CPF: pela pontuação ou, nas outras formas (que podem ser telefone), pelos verificadores.

    Args:
        trecho: Onze dígitos, com ou sem pontuação.
    """
    if _CPF_PONTUADO.fullmatch(trecho):
        return True
    digitos = [int(d) for d in trecho if d.isdigit()]
    return all(
        sum(d * peso for d, peso in zip(digitos, range(n + 1, 1, -1))) * 10 % 11 % 10 == digitos[n] for n in (9, 10)
    )


def sem_cpf(texto: str | None, documento: str = "") -> str | None:
    """O texto com os CPFs trocados por ``[CPF omitido]``.

    Args:
        texto: O texto, ou nulo.
        documento: O CPF que se sabe ser da pessoa, em dígitos, que sai também se os verificadores não fecham.

    Returns:
        str | None: O texto sem os CPFs.
    """
    def trocar(achado: re.Match[str]) -> str:
        conhecido = re.sub(r"\D", "", achado[0]) == documento
        return "[CPF omitido]" if conhecido or e_cpf(achado[0]) else achado[0]

    return texto and _CPF.sub(trocar, texto)
