# Minimal n8n image with Python3 support
FROM n8nio/n8n:latest

# Switch to root to install packages
USER root

# Install minimal Python3 setup
RUN apk add --no-cache \
    python3 \
    py3-pip \
    git \
    bash \
    curl \
    openjdk8-jdk \
    openjdk11-jdk \
    openjdk17-jdk \
    openjdk21-jdk \
    maven \
    && rm -rf /var/cache/apk/*

# Set default Java version to 17
ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk
ENV PATH=$JAVA_HOME/bin:$PATH

# Create symlink for python command
RUN ln -sf python3 /usr/bin/python

# Create directories for scripts and data
RUN mkdir -p /data/scripts /data/templates /data/docs /data/reports

# Set working directory
WORKDIR /home/node

# Install QCT CLI
RUN curl --proto '=https' --tlsv1.2 -sSf "https://desktop-release.codewhisperer.us-east-1.amazonaws.com/amzn_qct_cli/amzn_qct_cli-1.2.1.zip" -o "qct.zip"
RUN unzip qct.zip -d qct
RUN python -m venv qct-cli
RUN source qct-cli/bin/activate && \
    pip install qct/Linux_aarch64/amzn_qct_cli-1.2.1-py3-none-any.whl && \
    exit
COPY configs/configuration.ini /root/.aws/qcodetransform/configuration.ini

# Switch back to node user for n8n
USER node

# Install Q CLI
RUN curl --proto '=https' --tlsv1.2 -sSf "https://desktop-release.q.us-east-1.amazonaws.com/latest/q-aarch64-linux-musl.zip" -o "q.zip"
RUN unzip q.zip
#RUN ./q/install.sh
RUN export PATH=$PATH:~/.local/bin
RUN export PATH=$PATH:.local/bin
COPY configs/dependency_upgrade_file_guide.txt /home/node/dependency_upgrade_file_guide.txt
COPY configs/test_guide.txt /home/node/test_guide.txt