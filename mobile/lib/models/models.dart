class AppUser {
  final int id;
  final String username, fullName, role, studentId, course, phone, email;
  AppUser.fromJson(Map<String, dynamic> j)
      : id = j['id'],
        username = j['username'] ?? '',
        fullName = j['full_name'] ?? '',
        role = j['role'] ?? 'student',
        studentId = j['student_id'] ?? '',
        course = j['course'] ?? '',
        phone = j['phone'] ?? '',
        email = j['email'] ?? '';
  bool get isStaff => role == 'records' || role == 'admin';
}

class DocType {
  final int id;
  final String name, description, requirements, guidelines, releaseInstructions, fee;
  DocType.fromJson(Map<String, dynamic> j)
      : id = j['id'],
        name = j['name'] ?? '',
        description = j['description'] ?? '',
        requirements = j['requirements'] ?? '',
        guidelines = j['guidelines'] ?? '',
        releaseInstructions = j['release_instructions'] ?? '',
        fee = '${j['fee'] ?? ''}';
}

class RequestSummary {
  final int id, copies;
  final String number, studentName, studentId, docName, purpose, status, statusDisplay, assignedTo;
  final DateTime createdAt;
  RequestSummary.fromJson(Map<String, dynamic> j)
      : id = j['id'],
        copies = j['copies'] ?? 1,
        number = j['request_number'] ?? '',
        studentName = j['student_name'] ?? '',
        studentId = j['student_id'] ?? '',
        docName = j['document_type_name'] ?? '',
        purpose = j['purpose'] ?? '',
        status = j['status'] ?? '',
        statusDisplay = j['status_display'] ?? '',
        assignedTo = j['assigned_to_name'] ?? '',
        createdAt = DateTime.parse(j['created_at']).toLocal();
}

class AttachmentItem {
  final int id, size;
  final String name, contentType, url;
  AttachmentItem.fromJson(Map<String, dynamic> j)
      : id = j['id'],
        size = j['size'] ?? 0,
        name = j['original_name'] ?? '',
        contentType = j['content_type'] ?? '',
        url = j['download_url'] ?? '';
  bool get isImage => name.toLowerCase().endsWith('.jpg') ||
      name.toLowerCase().endsWith('.jpeg') || name.toLowerCase().endsWith('.png');
}

class HistoryItem {
  final String toStatus, actor, note;
  final DateTime at;
  HistoryItem.fromJson(Map<String, dynamic> j)
      : toStatus = j['to_status'] ?? '',
        actor = j['actor_name'] ?? '',
        note = j['note'] ?? '',
        at = DateTime.parse(j['created_at']).toLocal();
}

class ReleaseInfo {
  final String recipient, method, by, note;
  final DateTime at;
  ReleaseInfo.fromJson(Map<String, dynamic> j)
      : recipient = j['recipient_name'] ?? '',
        method = j['delivery_method_display'] ?? '',
        by = j['released_by_name'] ?? '',
        note = j['note'] ?? '',
        at = DateTime.parse(j['released_at']).toLocal();
}

class RequestDetail {
  final RequestSummary summary;
  final DocType docType;
  final String rejectionReason;
  final List<AttachmentItem> attachments;
  final List<HistoryItem> history;
  final ReleaseInfo? release;
  final List<String> allowedTransitions;
  RequestDetail.fromJson(Map<String, dynamic> j)
      : summary = RequestSummary.fromJson(j),
        docType = DocType.fromJson(j['document_type']),
        rejectionReason = j['rejection_reason'] ?? '',
        attachments = (j['attachments'] as List).map((e) => AttachmentItem.fromJson(e)).toList(),
        history = (j['history'] as List).map((e) => HistoryItem.fromJson(e)).toList(),
        release = j['release'] == null ? null : ReleaseInfo.fromJson(j['release']),
        allowedTransitions = List<String>.from(j['allowed_transitions'] ?? []);
}

class NotificationItem {
  final int id;
  final int? requestId;
  final String message;
  final bool isRead;
  final DateTime at;
  NotificationItem.fromJson(Map<String, dynamic> j)
      : id = j['id'],
        requestId = j['request_id'],
        message = j['message'] ?? '',
        isRead = j['is_read'] ?? false,
        at = DateTime.parse(j['created_at']).toLocal();
}

const statusLabels = {
  'submitted': 'Submitted',
  'under_verification': 'Under Verification',
  'for_processing': 'For Processing',
  'ready_for_release': 'Ready for Release',
  'released': 'Released',
  'rejected': 'Rejected',
};
