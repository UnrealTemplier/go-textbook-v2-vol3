.PHONY: all fmt vet test test-race fuzz build clean

APP_NAME := orderstream
BUILD_DIR := bin
VERSION ?= $(shell git describe --tags --always --dirty 2>/dev/null || echo "dev")
LDFLAGS := -s -w -X main.version=$(VERSION)

all: fmt vet test-race build

fmt:
	gofmt -s -w .

vet:
	go vet ./...

test:
	go test -count=1 ./...

test-race:
	go test -race -count=1 ./...

fuzz:
	go test -fuzz=FuzzParseOrderRequest -fuzztime=10s ./step04

build:
	@mkdir -p $(BUILD_DIR)
	CGO_ENABLED=0 go build -trimpath -ldflags="$(LDFLAGS)" -o $(BUILD_DIR)/$(APP_NAME) ./final/cmd/orderstream

clean:
	rm -rf $(BUILD_DIR)
