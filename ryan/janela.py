def manutencao_na_janela(dias_ate_manutencao, limite_dias, incluir_vencidos):
    """O dia do vencimento e o último dia da janela são inclusivos."""
    if dias_ate_manutencao < 0:
        return incluir_vencidos
    return dias_ate_manutencao <= limite_dias
