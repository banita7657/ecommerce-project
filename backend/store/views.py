from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth.models import User
from.serializers import RegisterSerializer, UserSerializer
from rest_framework import status 
from . models import Product, Category,Cart, CartItem, Order,OrderItem
from . serializers import ProductSerializer, CategorySerializer, CartSerializer, CartItemSerializer
from django.shortcuts import get_object_or_404

@api_view(['GET'])
def get_products(request):
    products = Product.objects.all()
    serializer = ProductSerializer(products, many = True)
    return Response(serializer.data)



@api_view(['GET'])
def get_product(request, pk):
    try:
        product = Product.objects.get(id=pk)
        serializer = ProductSerializer(product, context={'request': request})
        return Response(serializer.data)
    except Product.DoesNotExist:
        return Response({'error': 'product not found'}, status=404)
    
    

@api_view(['GET'])
def get_categories(request):
    categories = Category.objects.all()
    serializer = CategorySerializer(categories, many = True)
    return Response(serializer.data)



@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_cart(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    serializer = CartSerializer(cart)
    return Response(serializer.data)



def get_current_cart(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    return cart


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_to_cart(request):
    product_id = request.data.get('product_id')
    print("DEBUG product_id:", product_id)   # temporary, remove later
    if not product_id:
        return Response({'error': 'product_id is required'}, status=400)

    product = get_object_or_404(Product, id=product_id)
    cart = get_current_cart(request)
    item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        item.quantity += 1
        item.save()

    return Response({
        'message': 'product added to cart',
        'cart': CartSerializer(cart, context={'request': request}).data,
    })
    
    
    

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_cart_quantity(request):
    item_id = request.data.get('item_id')
    quantity = request.data.get('quantity')
    
    if not item_id or quantity is None:
        return Response({'error':'item ID & quantity are required'}, status=400)
    
    try:
        item = CartItem.objects.get(id=item_id)
        if int(quantity)<1:
            item.delete()
            return Response({'error':'Quantity must be at least 1'}, status=400)
        
        item.quantity = quantity
        item.save()
        serializer = CartItemSerializer(item)
        return Response(serializer.data)
    except CartItem.DoesNotExist:
        return Response({'error': 'cart item not found'}, status=404)



@api_view(['POST'])
@permission_classes([IsAuthenticated])
def remove_from_cart(request):
    item_id = request.data.get('item_id')
    CartItem.objects.filter(id=item_id).delete()
    return Response({'message':'item removed from cart'}) 
    


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_order(request):
    try:
        data = request.data
        name = data.get('name')
        address = data.get('address')
        phone = data.get('phone')
        payment_method = data.get('payment_method', 'COD')
        
        #VALIDATE PHONE NUMBER
        if not phone.isdigit() or len(phone) < 10:
            return Response({'error':'Invalid phone number'}, status=400)
        
            
           
        # GET USER'S CART
        cart, created = Cart.objects.get_or_create(user=request.user)
        if not cart.items.exists():
            return Response({'error':'Cart is empty'}, status=400)
        
        total = sum([item.product.price * item.quantity for item in cart.items.all()])
        
        #CREATE ORDER
        order = Order.objects.create(
            user =request.user,
            total_amount = total,
        )
        
        #CREATE ORDER ITEMS
        for item in cart.items.all():
            OrderItem.objects.create(
                order = order,
                product = item.product,
                quantity = item.quantity,
                price = item.product.price,
            )
            
        #CLEAR THE CART
        cart.items.all().delete()
        return Response({ 
            "message":"Order placed successfully",
            "order_id":order.id,
        })
    except Exception as e:
        return Response({"error":str(e)}, status=500)
    



@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    serializer = RegisterSerializer(data=request.data)
    if serializer . is_valid():
        user = serializer.save()
        return Response({"message":"User created successfully", "user":UserSerializer(user).data}, status = status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



