-- Test Data Setup for AI Chat Testing
-- Created for test1 user (ID: 10) to test logistics functionality
-- All orders are set as undelivered (is_delivered = FALSE)

INSERT INTO logistics_tracking (
    order_id, customer_id, merchant_id, product_id, status, tracking_number,
    carrier, estimated_delivery, current_location, is_delivered
) VALUES
-- merchant janesmith (ID: 8)
('ORD-2025-1001', 10, 8, 1, 'in_transit', '1Z987ABC1234567890', 'FedEx', '2025-11-05 15:00:00', 'Memphis, TN', FALSE),
('ORD-2025-1002', 10, 8, 4, 'in_transit', '1Z987ABC1234567891', 'FedEx', '2025-11-06 12:00:00', 'Louisville, KY', FALSE),

-- merchant merchant2024 (ID: 1005)
('ORD-2025-1003', 10, 1005, 2, 'shipped', 'UPS987654321098765', 'UPS', '2025-11-04 14:30:00', 'Louisville, KY', FALSE),
('ORD-2025-1004', 10, 1005, 1000, 'in_transit', 'UPS987654321098766', 'UPS', '2025-11-05 16:00:00', 'Chicago, IL', FALSE),

-- merchant_test (ID: 14)
('ORD-2025-1005', 10, 14, 3, 'shipped', 'USPS123456789012345', 'USPS', '2025-11-07 10:00:00', 'San Francisco, CA', FALSE),
('ORD-2025-1006', 10, 14, 1001, 'in_transit', 'USPS123456789012346', 'USPS', '2025-11-06 11:30:00', 'Los Angeles, CA', FALSE),

-- merchant_test_user (ID: 1000)
('ORD-2025-1007', 10, 1000, 1002, 'shipped', 'DHL567890123456789', 'DHL', '2025-11-04 09:00:00', 'Cincinnati, OH', FALSE),
('ORD-2025-1008', 10, 1000, 1003, 'in_transit', 'DHL567890123456790', 'DHL', '2025-11-05 14:00:00', 'Atlanta, GA', FALSE),

-- mtest1 (ID: 17)
('ORD-2025-1009', 10, 17, 1004, 'shipped', 'AMZN123456789012345', 'Amazon Logistics', '2025-11-03 18:00:00', 'Phoenix, AZ', FALSE),

-- testmerchant (ID: 13)
('ORD-2025-1010', 10, 13, 5, 'in_transit', 'ONTRAC987654321098', 'OnTrac', '2025-11-06 13:00:00', 'Sacramento, CA', FALSE),

-- testmerchant2 (ID: 15)
('ORD-2025-1011', 10, 15, 1, 'shipped', 'PRIORITY123456789012', 'USPS Priority', '2025-11-08 16:00:00', 'New York, NY', FALSE);

-- Update test1 user password to '111111'
UPDATE users SET password_hash = 'scrypt:32768:8:1$yp5IxfkU4bx7isRp$6dc9ed8b6b4d28550395bbc01371a00e678b50f5efd0a6d45414ee9287cf7ab4cf6e344a742800782d30572445b152548e04dfecf1eaae6fd337c38bd4ad76bf' WHERE username = 'test1';