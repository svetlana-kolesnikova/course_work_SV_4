from django.urls import path

from .views import (AttemptListView, HomeView, MailingCreateView, MailingDeleteView, MailingListView,
                    MailingUpdateView, MessageCreateView, MessageDeleteView, MessageListView, MessageUpdateView,
                    RecipientCreateView, RecipientDeleteView, RecipientListView, RecipientUpdateView, send_mailing)

app_name = "mailings"

urlpatterns = [
    # recipients
    path("recipients/", RecipientListView.as_view(), name="recipients_list"),
    path("recipients/create/", RecipientCreateView.as_view(), name="recipients_create"),
    path("recipients/<int:pk>/update/", RecipientUpdateView.as_view(), name="recipients_update"),
    path("recipients/<int:pk>/delete/", RecipientDeleteView.as_view(), name="recipients_delete"),

    # messages
    path("messages/", MessageListView.as_view(), name="messages_list"),
    path("messages/create/", MessageCreateView.as_view(), name="messages_create"),
    path("messages/<int:pk>/update/", MessageUpdateView.as_view(), name="messages_update"),
    path("messages/<int:pk>/delete/", MessageDeleteView.as_view(), name="messages_delete"),

    # mailings
    path("", MailingListView.as_view(), name="list"),
    path("home/", HomeView.as_view(), name="home"),
    path("create/", MailingCreateView.as_view(), name="create"),
    path("<int:pk>/update/", MailingUpdateView.as_view(), name="update"),
    path("<int:pk>/delete/", MailingDeleteView.as_view(), name="delete"),
    path("<int:pk>/send/", send_mailing, name="send"),

    # attempts
    path("attempts/", AttemptListView.as_view(), name="attempts"),
]
