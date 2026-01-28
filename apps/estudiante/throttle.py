from rest_framework.throttling import AnonRateThrottle, UserRateThrottle

class Estudiante(UserRateThrottle):
    scope ='estudiante'
    def get_cache_key(self, request, view):
        if request.user.is_authenticated:
            ident = f"user_{request.user.id}"
        else:
            ident=self.get_ident(request)
            return f"throttle_{self.scope}_{ident}"