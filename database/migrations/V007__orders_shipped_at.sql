alter table orders add column shipped_at timestamptz;

create index orders_shipped_at_idx on orders (shipped_at);
