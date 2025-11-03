package com.yourcompany.grpc;

import com.yourcompany.grpc.client.IntrospectionClient;
import com.yourcompany.grpc.proxy.DynamicServiceProxy;
import io.grpc.ManagedChannel;
import io.grpc.ManagedChannelBuilder;

import java.util.*;

public class MainClient {
    public static void main(String[] args) throws Exception {
        // 1. Kết nối tới server
        ManagedChannel channel = ManagedChannelBuilder
                .forAddress("localhost", 50051)
                .usePlaintext()
                .build();
 
        System.out.println("=".repeat(70));
        System.out.println("🚀 DYNAMIC GRPC CLIENT - MULTI-TYPE DATA SUPPORT");
        System.out.println("=".repeat(70));

        // 2. Discovery services
        discoverServices(channel);

        // 3. Test các loại request khác nhau
        System.out.println("\n" + "=".repeat(70));
        System.out.println("📊 TESTING DIFFERENT DATA TYPES");
        System.out.println("=".repeat(70));

        testJsonRequest(channel);
        testPaginatedRequest(channel);
        testValidationError(channel);

        // 4. Cleanup
        channel.shutdown();
        System.out.println("\n✅ All tests completed!");
    }

    // ===== EXAMPLE 1: JSON Request/Response =====
    private static void testJsonRequest(ManagedChannel channel) {
        System.out.println("\n--- Example 1: JSON Request ---");

        Map<String, Object> request = Map.of("id", 1);
        Map<String, Object> response = DynamicServiceProxy.callMethod(
                "UserService",
                "get_user_by_id",
                request,
                channel);

        printResponse("Get User by ID", response);
    }

    // ===== EXAMPLE 2: Paginated Response =====
    private static void testPaginatedRequest(ManagedChannel channel) {
        System.out.println("\n--- Example 2: Paginated Request ---");

        Map<String, Object> request = Map.of(
                "page", 1,
                "page_size", 10,
                "search", "ali");

        Map<String, Object> response = DynamicServiceProxy.callMethod(
                "UserService",
                "list_users",
                request,
                channel);

        printResponse("List Users (Paginated)", response);

        // Show pagination info
        if (response.containsKey("pagination")) {
            @SuppressWarnings("unchecked")
            Map<String, Object> pagination = (Map<String, Object>) response.get("pagination");
            System.out.println("   📄 Pagination:");
            System.out.println("      Page: " + pagination.get("page"));
            System.out.println("      Total items: " + pagination.get("total_items"));
            System.out.println("      Has next: " + pagination.get("has_next"));
        }
    }

    // ===== EXAMPLE 3: Validation Error =====
    private static void testValidationError(ManagedChannel channel) {
        System.out.println("\n--- Example 3: Validation Error ---");

        // Missing required field
        Map<String, Object> request = Map.of("name", "John");

        Map<String, Object> response = DynamicServiceProxy.callMethod(
                "UserService",
                "create_user",
                request,
                channel);

        printResponse("Create User (Validation Error)", response);

        // Show validation errors
        @SuppressWarnings("unchecked")
        Map<String, Object> status = (Map<String, Object>) response.get("status");
        if ("VALIDATION_ERROR".equals(status.get("code"))) {
            @SuppressWarnings("unchecked")
            List<Map<String, Object>> errors = (List<Map<String, Object>>) status.get("errors");
            System.out.println("   ❌ Validation Errors:");
            for (Map<String, Object> error : errors) {
                System.out.println("      - Field: " + error.get("field"));
                System.out.println("        Code: " + error.get("code"));
                System.out.println("        Message: " + error.get("message"));
            }
        }
    }

    // ===== Helper: Discover Services =====
    private static void discoverServices(ManagedChannel channel) {
        IntrospectionClient introspection = new IntrospectionClient("localhost", 50051);
        Map<String, List<String>> services = introspection.discoverServices();

        System.out.println("\n📋 DISCOVERED SERVICES:");
        services.forEach((serviceName, methods) -> {
            System.out.println("   📦 " + serviceName + ":");
            methods.forEach(m -> System.out.println("      ✓ " + m));
        });

        introspection.shutdown();
    }

    // ===== Helper: Print Response =====
    @SuppressWarnings("unchecked")
    private static void printResponse(String title, Map<String, Object> response) {
        System.out.println("\n   📬 Response: " + title);

        // Print status
        Map<String, Object> status = (Map<String, Object>) response.get("status");
        String statusIcon = "SUCCESS".equals(status.get("code")) ? "✅" : "❌";
        System.out.println("      " + statusIcon + " Status: " + status.get("code"));
        System.out.println("         Message: " + status.get("message"));

        // Print data if available
        if (response.containsKey("data") && response.get("data") != null) {
            Map<String, Object> data = (Map<String, Object>) response.get("data");
            System.out.println("      📊 Data:");
            data.forEach((key, value) -> {
                System.out.println("         " + key + ": " + value);
            });
        }

        // Print metadata
        Map<String, Object> metadata = (Map<String, Object>) response.get("metadata");
        System.out.println("      ⏱️  Processing time: " +
                metadata.get("processing_time_ms") + "ms");
    }
}
