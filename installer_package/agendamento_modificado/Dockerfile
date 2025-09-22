FROM php:8.2-apache

# Instala dependências, extensão pdo_sqlite e define ServerName para o Apache
RUN apt-get update && apt-get install -y libsqlite3-dev \
    && docker-php-ext-install pdo_sqlite \
    && echo "ServerName examesneurologicos.com.br" >> /etc/apache2/apache2.conf

WORKDIR /var/www/html
COPY . .
RUN chown -R www-data:www-data /var/www/html
EXPOSE 80
