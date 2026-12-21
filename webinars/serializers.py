from rest_framework import serializers
from models.models import Webinar

class ProfileSerializer(serializers.ModelSerializer):
    def validate_price(self, value):
        if self.instance is not None and value != self.instance.price:
            raise serializers.ValidationError(
                "Price changes are not supported through this API."
            )
        return value
    class Meta:
        read_only_fields = ["id","type"]
        model = Webinar
        fields = ["id",'name', 'description', 'title_image',"hosted_at","link",
                  "ticket_expiration","type","price",
                  "stock","category"]