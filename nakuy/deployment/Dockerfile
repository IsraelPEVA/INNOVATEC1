# --------
# Etapa 1: Compilación
# --------
FROM rust:1.75 as builder

WORKDIR /app

# copiar archivos de dependencias primero
COPY backend/Cargo.toml backend/Cargo.lock ./

# crear proyecto temporal para cachear dependencias
RUN mkdir src && echo "fn main(){}" > src/main.rs
RUN cargo build --release
RUN rm -rf src

# copiar código real
COPY backend/src ./src
COPY backend/migrations ./migrations

# compilar
RUN cargo build --release

# --------
# Etapa 2: Imagen final
# --------
FROM debian:bookworm-slim

WORKDIR /app

COPY --from=builder /app/target/release/backend /app/backend
COPY backend/migrations ./migrations

EXPOSE 8080

CMD ["./backend"]