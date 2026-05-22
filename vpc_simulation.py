import json

class Subnet:
    def __init__(self, name, cidr_block, availability_zone):
        self.name = name
        self.cidr_block = cidr_block
        self.availability_zone = availability_zone
        self.route_table = None # Placeholder for route table association

    def __str__(self):
        return f"Subnet(name='{self.name}', cidr_block='{self.cidr_block}', az='{self.availability_zone}')"

class RouteTable:
    def __init__(self, name, routes=None):
        self.name = name
        self.routes = routes if routes is not None else []

    def add_route(self, destination_cidr_block, target_gateway):
        self.routes.append({'destination': destination_cidr_block, 'target': target_gateway})

    def __str__(self):
        return f"RouteTable(name='{self.name}', routes={self.routes})"

class VPC:
    def __init__(self, name, cidr_block):
        self.name = name
        self.cidr_block = cidr_block
        self.subnets = []
        self.route_tables = {}
        self.internet_gateway = None # Placeholder for IGW

    def create_subnet(self, name, cidr_block, availability_zone):
        # Basic validation: Ensure subnet CIDR is within VPC CIDR
        if not self._is_cidr_within_vpc(cidr_block):
            raise ValueError(f"Subnet CIDR {cidr_block} is not within VPC CIDR {self.cidr_block}")
        subnet = Subnet(name, cidr_block, availability_zone)
        self.subnets.append(subnet)
        return subnet

    def create_route_table(self, name, routes=None):
        rt = RouteTable(name, routes)
        self.route_tables[name] = rt
        return rt

    def associate_route_table(self, subnet, route_table_name):
        if route_table_name not in self.route_tables:
            raise ValueError(f"Route table '{route_table_name}' not found.")
        rt = self.route_tables[route_table_name]
        subnet.route_table = rt

    def _is_cidr_within_vpc(self, subnet_cidr):
        # This is a simplified check. Real CIDR math is more complex.
        vpc_prefix = self.cidr_block.split('/')[0]
        subnet_prefix = subnet_cidr.split('/')[0]
        return subnet_prefix.startswith(vpc_prefix)

    def __str__(self):
        subnet_str = '\n  '.join(str(s) for s in self.subnets)
        rt_str = '\n  '.join(str(rt) for rt in self.route_tables.values())
        return f"VPC(name='{self.name}', cidr_block='{self.cidr_block}')\n  Subnets:\n  {subnet_str}\n  Route Tables:\n  {rt_str}"

# --- Example Usage ---
if __name__ == "__main__":
    # 1. Create a VPC
    my_vpc = VPC("MyDevVPC", "10.0.0.0/16")
    print(f"Created VPC: {my_vpc.name} with CIDR {my_vpc.cidr_block}")

    # 2. Create Subnets (e.g., public and private)
    # Public subnet in us-east-1a
    public_subnet_1 = my_vpc.create_subnet("PublicSubnet1", "10.0.1.0/24", "us-east-1a")
    # Private subnet in us-east-1b
    private_subnet_1 = my_vpc.create_subnet("PrivateSubnet1", "10.0.2.0/24", "us-east-1b")
    print(f"Created Subnets: {public_subnet_1.name}, {private_subnet_1.name}")

    # 3. Create Route Tables
    # Route table for public subnet (route to internet)
    public_rt = my_vpc.create_route_table("PublicRouteTable")
    # Placeholder for Internet Gateway (IGW)
    internet_gateway_id = "igw-0123456789abcdef0"
    public_rt.add_route("0.0.0.0/0", internet_gateway_id)

    # Route table for private subnet (no direct internet access by default)
    private_rt = my_vpc.create_route_table("PrivateRouteTable")

    print(f"Created Route Tables: {public_rt.name}, {private_rt.name}")

    # 4. Associate Subnets with Route Tables
    my_vpc.associate_route_table(public_subnet_1, public_rt.name)
    my_vpc.associate_route_table(private_subnet_1, private_rt.name)
    print(f"Associated {public_subnet_1.name} with {public_rt.name}")
    print(f"Associated {private_subnet_1.name} with {private_rt.name}")

    # 5. Print the VPC structure
    print("\n--- VPC Structure ---")
    print(my_vpc)

    # Example of trying to create an invalid subnet CIDR
    try:
        invalid_subnet = my_vpc.create_subnet("InvalidSubnet", "192.168.1.0/24", "us-east-1c")
    except ValueError as e:
        print(f"\nError creating subnet: {e}")
