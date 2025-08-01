from src.models.user import db
from datetime import datetime

class HistoricoMensual(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    id_usuario = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    mes_anio = db.Column(db.String(7), nullable=False)  # 'YYYY-MM'
    ingresos_totales = db.Column(db.Float, default=0.0)
    gastos_fijos_totales = db.Column(db.Float, default=0.0)
    gastos_variables_totales = db.Column(db.Float, default=0.0)
    ahorro_generado = db.Column(db.Float, default=0.0)
    saldo_final = db.Column(db.Float, default=0.0)
    fecha_cierre = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<HistoricoMensual {self.mes_anio}>'

    def to_dict(self):
        return {
            'id': self.id,
            'id_usuario': self.id_usuario,
            'mes_anio': self.mes_anio,
            'ingresos_totales': self.ingresos_totales,
            'gastos_fijos_totales': self.gastos_fijos_totales,
            'gastos_variables_totales': self.gastos_variables_totales,
            'ahorro_generado': self.ahorro_generado,
            'saldo_final': self.saldo_final,
            'fecha_cierre': self.fecha_cierre.isoformat() if self.fecha_cierre else None
        }

