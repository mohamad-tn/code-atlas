namespace Shop.Inventory;
public class StockHandler : IDistributedEventHandler<OrderCreatedEto>
{
    public Task HandleEventAsync(OrderCreatedEto e) => Task.CompletedTask;
}
