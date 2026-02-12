"""Initial schema creation.

Revision ID: 001_initial
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

revision = '001_initial'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table(
        'prices_raw',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('symbol', sa.String(20), nullable=False),
        sa.Column('timestamp', sa.DateTime, nullable=False),
        sa.Column('open', sa.Float, nullable=False),
        sa.Column('high', sa.Float, nullable=False),
        sa.Column('low', sa.Float, nullable=False),
        sa.Column('close', sa.Float, nullable=False),
        sa.Column('volume', sa.Integer, nullable=False),
        sa.Column('source', sa.String(50), nullable=False),
        sa.Column('idempotency_key', sa.String(255), unique=True),
        sa.Column('created_at', sa.DateTime, default=sa.func.now()),
    )
    op.create_index('idx_prices_raw_symbol_timestamp', 'prices_raw', ['symbol', 'timestamp'])
    
    op.create_table(
        'filtered_moves',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('symbol', sa.String(20), nullable=False),
        sa.Column('timestamp', sa.DateTime, nullable=False),
        sa.Column('pct_change', sa.Float, nullable=False),
        sa.Column('confidence', sa.Float, nullable=False),
        sa.Column('created_at', sa.DateTime, default=sa.func.now()),
    )
    op.create_index('idx_filtered_moves_symbol_timestamp', 'filtered_moves', ['symbol', 'timestamp'])
    
    op.create_table(
        'signals',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('symbol', sa.String(20), nullable=False),
        sa.Column('signal_type', sa.String(50), nullable=False),
        sa.Column('strength', sa.Float, nullable=False),
        sa.Column('timestamp', sa.DateTime, nullable=False),
        sa.Column('created_at', sa.DateTime, default=sa.func.now()),
    )
    op.create_index('idx_signals_symbol_timestamp', 'signals', ['symbol', 'timestamp'])
    
    op.create_table(
        'predictions',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('symbol', sa.String(20), nullable=False),
        sa.Column('action', sa.String(20), nullable=False),
        sa.Column('confidence', sa.Float, nullable=False),
        sa.Column('timestamp', sa.DateTime, nullable=False),
        sa.Column('created_at', sa.DateTime, default=sa.func.now()),
    )
    op.create_index('idx_predictions_symbol_timestamp', 'predictions', ['symbol', 'timestamp'])
    
    op.create_table(
        'signal_performance',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('signal_type', sa.String(50), nullable=False),
        sa.Column('win_rate', sa.Float, nullable=False),
        sa.Column('profit_factor', sa.Float, nullable=False),
        sa.Column('date', sa.Date, nullable=False),
        sa.Column('created_at', sa.DateTime, default=sa.func.now()),
    )
    op.create_index('idx_signal_performance_date', 'signal_performance', ['date'])
    
    op.create_table(
        'signal_weights',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('breakout_weight', sa.Float, nullable=False),
        sa.Column('momentum_weight', sa.Float, nullable=False),
        sa.Column('volume_weight', sa.Float, nullable=False),
        sa.Column('version', sa.Integer, nullable=False),
        sa.Column('created_at', sa.DateTime, default=sa.func.now()),
    )
    
    op.create_table(
        'market_regime',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('symbol', sa.String(20), nullable=False),
        sa.Column('regime', sa.String(50), nullable=False),
        sa.Column('strength', sa.Float, nullable=False),
        sa.Column('date', sa.Date, nullable=False),
        sa.Column('created_at', sa.DateTime, default=sa.func.now()),
    )
    op.create_index('idx_market_regime_date', 'market_regime', ['date'])

def downgrade():
    op.drop_table('market_regime')
    op.drop_table('signal_weights')
    op.drop_table('signal_performance')
    op.drop_table('predictions')
    op.drop_table('signals')
    op.drop_table('filtered_moves')
    op.drop_table('prices_raw')
