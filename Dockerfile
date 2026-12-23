# CiteLibre user documentation: static pages, no build step. Runs without root on the port 8080.
FROM nginxinc/nginx-unprivileged:1.27-alpine
# two processes are enough, the default is one per core of the machine
RUN sed -i 's/^worker_processes .*/worker_processes 2;/' /etc/nginx/nginx.conf
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY site/ /usr/share/nginx/html/
