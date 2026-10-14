create table orders (
  number     bigint generated always as identity (start with 10001) primary key,
  sku        text not null references products (sku),
  qty        integer not null check (qty > 0),
  status     text not null default 'placed',
  placed_at  timestamptz not null default now()
);

create index orders_sku_idx on orders (sku);
