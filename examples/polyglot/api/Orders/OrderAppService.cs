using Volo.Abp.Application.Services;
namespace Shop.Orders;
public class OrderAppService : ApplicationService
{
    private readonly ShopDbContext _db;
    public async Task CreateAsync(OrderInput input)
    {
        await _bus.PublishAsync(new OrderCreatedEto());
    }
}
