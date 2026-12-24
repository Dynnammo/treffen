FROM python:3.12
# Install netcat using it to wait for postgres connection
RUN apt-get update && apt-get -y dist-upgrade
RUN apt install -y netcat
# Set workdir
WORKDIR /src
# Set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1
# Install python dependencies
RUN pip install --upgrade pip
COPY requirements.txt .
RUN pip install -r requirements.txt
# Copy source code
COPY . .
# Copy docker entrypoint
COPY docker-entrypoint.sh /scripts/
RUN chmod +x /scripts/docker-entrypoint.sh
ENTRYPOINT ["/scripts/docker-entrypoint.sh"]
