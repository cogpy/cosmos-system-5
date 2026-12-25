export { BaseService, ServiceConfig, ServiceMessage, ServiceHealth } from './base-service';
export { 
  EventBusInterface, 
  ApiGatewayInterface, 
  MessageBroker, 
  createServiceId, 
  createMessage 
} from './communication';
export * from './src/system6';
export * from './src/signals';
export * from './src/clock';
export * from './src/wire';
