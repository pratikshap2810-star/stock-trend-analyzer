
FROM node:22-alpine

WORKDIR /app

# Install frontend dependencies
COPY package.json package-lock.json ./
RUN npm ci

# Copy React and Vite source files
COPY . .

EXPOSE 5173

# Make Vite accessible outside the container
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
