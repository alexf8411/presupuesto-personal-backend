from src.models.user import db
from datetime import datetime

class Ahorro(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    id_usuario = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    monto = db.Column(db.Float, nullable=False)
    fecha = db.Column(db.DateTime, default=datetime.utcnow)
    origen = db.Column(db.String(20), nullable=False)  # 'sobrante_mensual', 'manual'

    def __repr__(self):
        return f'<Ahorro {self.monto}>'

    def to_dict(self):
        return {
            'id': self.id,
            'id_usuario': self.id_usuario,
            'monto': self.monto,
            'fecha': self.fecha.isoformat() if self.fecha else None,
            'origen': self.origen
        }

