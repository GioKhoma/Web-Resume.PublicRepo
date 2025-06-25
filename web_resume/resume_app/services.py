from .models import Notification

def create_testimonial_notification(testimonials_owner, testimonials_maker, test_item, testimonial_text=None):
    message = f"{testimonials_maker.full_name} wrote a testimonial about you"
    if testimonial_text:
        preview = testimonial_text[:50] + "..." if len(testimonial_text) > 50 else testimonial_text
        message += f": '{preview}'"
    
    Notification.objects.create(
        receiver=testimonials_owner,
        sender=testimonials_maker,
        notification_type='testimonials',
        title="New Testimonial Received",
        message=message,
        testimonial_item=test_item
        # action_url=f"/profile/testimonials/"
    )


def make_notification_while_follow(follower, following):
    # follower follows following
    follower.following.add(following)
    
    # Create notification
    if follower != following:
        Notification.objects.create(
            title="New Follower",
            sender=follower,
            receiver=following,
            notification_type='follow',
            message=f"{follower.full_name} joined your fan club!"
        )