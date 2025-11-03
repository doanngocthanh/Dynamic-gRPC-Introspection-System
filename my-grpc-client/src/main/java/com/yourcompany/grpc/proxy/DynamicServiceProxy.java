package com.yourcompany.grpc.proxy;

import grpc.dynamic.GenericData.*;
import grpc.dynamic.DispatcherServiceGrpc;
import com.google.protobuf.Struct;
import com.google.protobuf.Value;
import com.google.protobuf.NullValue;
import com.google.protobuf.ByteString;
import com.google.protobuf.Timestamp;
import io.grpc.ManagedChannel;

import java.util.*;
import java.time.Instant;

public class DynamicServiceProxy {
    
    /**
     * GỌI METHOD VỚI JSON DATA (default)
     */
    public static Map<String, Object> callMethod(String serviceName,
                                                 String methodName,
                                                 Map<String, Object> jsonData,
                                                 ManagedChannel channel) {
        GenericRequest.Builder requestBuilder = GenericRequest.newBuilder()
            .setServiceName(serviceName)
            .setMethodName(methodName);
        
        // Add metadata
        requestBuilder.setMetadata(
            RequestMetadata.newBuilder()
                .setRequestId(UUID.randomUUID().toString())
                .setTimestamp(Timestamp.newBuilder()
                    .setSeconds(Instant.now().getEpochSecond()))
                .setClientId("java-client")
                .build()
        );
        
        // Convert JSON data to Struct
        Struct.Builder structBuilder = Struct.newBuilder();
        fillStruct(structBuilder, jsonData);
        requestBuilder.setJsonData(structBuilder.build());
        
        // Call dispatcher
        DispatcherServiceGrpc.DispatcherServiceBlockingStub stub = 
            DispatcherServiceGrpc.newBlockingStub(channel);
        GenericResponse response = stub.dispatch(requestBuilder.build());
        
        // Parse response
        return parseResponse(response);
    }
    
    /**
     * GỬI MULTI-PART DATA (nhiều file + JSON)
     */
    public static Map<String, Object> callMethodWithParts(
            String serviceName,
            String methodName,
            Map<String, DataPartInput> parts,
            ManagedChannel channel) {
        
        GenericRequest.Builder requestBuilder = GenericRequest.newBuilder()
            .setServiceName(serviceName)
            .setMethodName(methodName)
            .setMetadata(RequestMetadata.newBuilder()
                .setRequestId(UUID.randomUUID().toString())
                .setTimestamp(Timestamp.newBuilder()
                    .setSeconds(Instant.now().getEpochSecond()))
                .build());
        
        // Add all parts
        for (Map.Entry<String, DataPartInput> entry : parts.entrySet()) {
            DataPart.Builder partBuilder = DataPart.newBuilder()
                .setName(entry.getKey())
                .setContentType(entry.getValue().contentType);
            
            // Add metadata
            if (entry.getValue().metadata != null) {
                partBuilder.putAllMetadata(entry.getValue().metadata);
            }
            
            // Set data based on type
            if (entry.getValue().binaryData != null) {
                partBuilder.setBinary(ByteString.copyFrom(entry.getValue().binaryData));
            } else if (entry.getValue().jsonData != null) {
                Struct.Builder structBuilder = Struct.newBuilder();
                fillStruct(structBuilder, entry.getValue().jsonData);
                partBuilder.setJson(structBuilder.build());
            } else if (entry.getValue().textData != null) {
                partBuilder.setText(entry.getValue().textData);
            }
            
            requestBuilder.addParts(partBuilder.build());
        }
        
        DispatcherServiceGrpc.DispatcherServiceBlockingStub stub = 
            DispatcherServiceGrpc.newBlockingStub(channel);
        GenericResponse response = stub.dispatch(requestBuilder.build());
        
        return parseResponse(response);
    }
    
    /**
     * PARSE RESPONSE - Tự động detect response type
     */
    private static Map<String, Object> parseResponse(GenericResponse response) {
        Map<String, Object> result = new HashMap<>();
        
        // Parse status
        Map<String, Object> status = new HashMap<>();
        status.put("code", response.getStatus().getCode().name());
        status.put("message", response.getStatus().getMessage());
        
        if (response.getStatus().getErrorsCount() > 0) {
            List<Map<String, Object>> errors = new ArrayList<>();
            for (ErrorDetail error : response.getStatus().getErrorsList()) {
                Map<String, Object> errorMap = new HashMap<>();
                errorMap.put("field", error.getField());
                errorMap.put("code", error.getCode());
                errorMap.put("message", error.getMessage());
                errorMap.put("metadata", error.getMetadataMap());
                errors.add(errorMap);
            }
            status.put("errors", errors);
        }
        result.put("status", status);
        
        // Parse metadata
        Map<String, Object> metadata = new HashMap<>();
        metadata.put("request_id", response.getMetadata().getRequestId());
        metadata.put("processing_time_ms", response.getMetadata().getProcessingTimeMs());
        metadata.put("server_version", response.getMetadata().getServerVersion());
        metadata.put("headers", response.getMetadata().getHeadersMap());
        result.put("metadata", metadata);
        
        // Parse payload based on type
        String payloadType = response.getPayloadCase().name();
        
        if ("JSON_DATA".equals(payloadType)) {
            result.put("data", structToMap(response.getJsonData()));
        } else if ("BINARY_DATA".equals(payloadType)) {
            result.put("binary_data", response.getBinaryData().toByteArray());
        } else if ("TEXT_DATA".equals(payloadType)) {
            result.put("text_data", response.getTextData());
        }
        
        // Parse pagination if available
        if (response.hasPagination()) {
            Map<String, Object> pagination = new HashMap<>();
            pagination.put("page", response.getPagination().getPage());
            pagination.put("page_size", response.getPagination().getPageSize());
            pagination.put("total_items", response.getPagination().getTotalItems());
            pagination.put("total_pages", response.getPagination().getTotalPages());
            pagination.put("has_next", response.getPagination().getHasNext());
            pagination.put("has_previous", response.getPagination().getHasPrevious());
            result.put("pagination", pagination);
        }
        
        return result;
    }
    
    // ===== Helper Methods =====
    
    private static void fillStruct(Struct.Builder builder, Map<String, Object> map) {
        for (Map.Entry<String, Object> entry : map.entrySet()) {
            builder.putFields(entry.getKey(), toValue(entry.getValue()));
        }
    }
    
    private static Value toValue(Object obj) {
        if (obj == null) {
            return Value.newBuilder().setNullValue(NullValue.NULL_VALUE).build();
        } else if (obj instanceof String) {
            return Value.newBuilder().setStringValue((String) obj).build();
        } else if (obj instanceof Number) {
            return Value.newBuilder()
                .setNumberValue(((Number) obj).doubleValue()).build();
        } else if (obj instanceof Boolean) {
            return Value.newBuilder().setBoolValue((Boolean) obj).build();
        } else if (obj instanceof Map) {
            Struct.Builder structBuilder = Struct.newBuilder();
            fillStruct(structBuilder, (Map<String, Object>) obj);
            return Value.newBuilder().setStructValue(structBuilder).build();
        } else if (obj instanceof Iterable) {
            com.google.protobuf.ListValue.Builder listBuilder = 
                com.google.protobuf.ListValue.newBuilder();
            for (Object item : (Iterable<?>) obj) {
                listBuilder.addValues(toValue(item));
            }
            return Value.newBuilder().setListValue(listBuilder).build();
        }
        return Value.newBuilder().setNullValue(NullValue.NULL_VALUE).build();
    }
    
    private static Map<String, Object> structToMap(Struct struct) {
        Map<String, Object> result = new HashMap<>();
        struct.getFieldsMap().forEach((key, value) -> {
            result.put(key, valueToObject(value));
        });
        return result;
    }
    
    private static Object valueToObject(Value value) {
        switch (value.getKindCase()) {
            case NULL_VALUE:
                return null;
            case NUMBER_VALUE:
                return value.getNumberValue();
            case STRING_VALUE:
                return value.getStringValue();
            case BOOL_VALUE:
                return value.getBoolValue();
            case STRUCT_VALUE:
                return structToMap(value.getStructValue());
            case LIST_VALUE:
                return value.getListValue().getValuesList()
                    .stream()
                    .map(DynamicServiceProxy::valueToObject)
                    .collect(java.util.stream.Collectors.toList());
            default:
                return null;
        }
    }
    
    /**
     * Helper class để build multi-part request
     */
    public static class DataPartInput {
        public String contentType;
        public byte[] binaryData;
        public Map<String, Object> jsonData;
        public String textData;
        public Map<String, String> metadata;
        
        public static DataPartInput binary(byte[] data, String contentType, String filename) {
            DataPartInput part = new DataPartInput();
            part.binaryData = data;
            part.contentType = contentType;
            part.metadata = new HashMap<>();
            part.metadata.put("filename", filename);
            return part;
        }
        
        public static DataPartInput json(Map<String, Object> data) {
            DataPartInput part = new DataPartInput();
            part.jsonData = data;
            part.contentType = "application/json";
            return part;
        }
        
        public static DataPartInput text(String data, String contentType) {
            DataPartInput part = new DataPartInput();
            part.textData = data;
            part.contentType = contentType;
            return part;
        }
    }
}
