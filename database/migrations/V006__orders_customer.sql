alter table orders add column customer integer references customers (number);

create index orders_customer_idx on orders (customer);
