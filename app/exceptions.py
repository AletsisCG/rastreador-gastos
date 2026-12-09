

class GastosError(Exception):
    """ Excepcion base para los errores del rastreador de gastos """
    pass


class MontoInvalidoError(GastosError):
    """Error cuando un monto o presupuesto es negativo o cero"""
    pass


class TipoMovInvalidoError(GastosError):
    """Error cuando un tipo de movimiento no es INGRESO o GASTO """
    pass


class FechaHoraInvalidaError(GastosError):
    """Error cuando la fecha o hora son inválidas o formato incorrecto"""
    pass
