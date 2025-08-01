from src.models.user import db
from datetime import datetime

class Gasto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    id_usuario = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    id_categoria = db.Column(db.Integer, db.ForeignKey('categoria.id'), nullable=False)
    monto_estimado = db.Column(db.Float, nullable=False)
    monto_real = db.Column(db.Float, default=0.0)
    fecha = db.Column(db.DateTime, default=datetime.utcnow)
    descripcion = db.Column(db.String(200))
    tipo_gasto = db.Column(db.String(10), nullable=False)  # 'fijo', 'variable'
    cronograma = db.Column(db.String(50))  # 'Segunda semana', 'Cuarta semana', etc.

    def __repr__(self):
        return f'<Gasto {self.monto_estimado}>'

    def to_dict(self):
        return {
            'id': self.id,
            'id_usuario': self.id_usuario,
            'id_categoria': self.id_categoria,
            'monto_estimado': self.monto_estimado,
            'monto_real': self.monto_real,
            'fecha': self.fecha.isoformat() if self.fecha else None,
            'descripcion': self.descripcion,
            'tipo_gasto': self.tipo_gasto,
            'cronograma': self.cronograma
        }

