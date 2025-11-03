package com.yourcompany.grpc.client;

import grpc.dynamic.Introspection.*;
import grpc.dynamic.ServiceIntrospectionGrpc;
import io.grpc.ManagedChannel;
import io.grpc.ManagedChannelBuilder;
import com.google.protobuf.Empty;
import java.util.List;
import java.util.Map;
import java.util.HashMap;
import java.util.stream.Collectors;

public class IntrospectionClient {
    private final ManagedChannel channel;
    private final ServiceIntrospectionGrpc.ServiceIntrospectionBlockingStub stub;
    
    public IntrospectionClient(String host, int port) {
        this.channel = ManagedChannelBuilder
            .forAddress(host, port)
            .usePlaintext()
            .build();
        this.stub = ServiceIntrospectionGrpc.newBlockingStub(channel);
    }
    
    /**
     * Lấy metadata của tất cả service
     * @return Map<ServiceName, List<MethodName>>
     */
    public Map<String, List<String>> discoverServices() {
        AvailableServicesResponse response = stub.getAvailableServices(
            Empty.getDefaultInstance()
        );
        
        Map<String, List<String>> serviceMap = new HashMap<>();
        
        for (ServiceInfo serviceInfo : response.getServicesList()) {
            List<String> methods = serviceInfo.getMethodsList()
                .stream()
                .map(MethodInfo::getName)
                .collect(Collectors.toList());
            
            serviceMap.put(serviceInfo.getName(), methods);
        }
        
        return serviceMap;
    }
    
    public void shutdown() {
        try {
            channel.shutdown();
        } catch (Exception e) {
            e.printStackTrace();
        }
    }
}
