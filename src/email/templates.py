"""
Email templates for approval notifications.
"""

from typing import Dict, Any
from datetime import datetime


def create_approval_email_html(pr_details: Dict[str, Any]) -> str:
    """
    Create professional HTML email template for PR approval request.

    Args:
        pr_details: PR record dictionary with all details

    Returns:
        HTML email body as string
    """
    pr_number = pr_details.get('PRNumber', 'N/A')
    material_name = pr_details.get('MaterialName', 'N/A')
    material_code = pr_details.get('MaterialCode', 'N/A')
    quantity = pr_details.get('Quantity', 0)
    unit_of_measure = pr_details.get('UnitOfMeasure', 'units')
    unit_price = pr_details.get('UnitPriceAtTime', 0.0)
    total_cost = pr_details.get('TotalEstimatedCost', 0.0)
    supplier_name = pr_details.get('SupplierName', 'Not specified')
    requested_by = pr_details.get('RequestedBy', 'Unknown')
    requested_at = pr_details.get('RequestedAt')
    status = pr_details.get('Status', 'Pending')

    # Format timestamp
    if requested_at:
        if isinstance(requested_at, datetime):
            timestamp = requested_at.strftime('%Y-%m-%d %H:%M:%S')
        else:
            timestamp = str(requested_at)
    else:
        timestamp = 'N/A'

    html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Purchase Requisition Approval Request - {pr_number}</title>
</head>
<body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif; background-color: #f3f4f6;">
    <table role="presentation" style="width: 100%; border-collapse: collapse; background-color: #f3f4f6; padding: 20px;">
        <tr>
            <td align="center">
                <table role="presentation" style="max-width: 600px; width: 100%; border-collapse: collapse; background-color: #ffffff; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                    <!-- Header -->
                    <tr>
                        <td style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px 20px; text-align: center; border-radius: 8px 8px 0 0;">
                            <h1 style="color: #ffffff; margin: 0; font-size: 28px; font-weight: 600;">🛒 PR Agent</h1>
                            <p style="color: rgba(255,255,255,0.9); margin: 8px 0 0 0; font-size: 16px;">Purchase Requisition Approval Request</p>
                        </td>
                    </tr>
                    
                    <!-- PR Number Banner -->
                    <tr>
                        <td style="padding: 30px 20px; text-align: center; background-color: #eff6ff; border-bottom: 3px solid #2563eb;">
                            <h2 style="color: #1e40af; margin: 0 0 8px 0; font-size: 24px; font-weight: 600;">PR Number</h2>
                            <div style="font-size: 36px; font-weight: bold; color: #1e3a8a; letter-spacing: 2px; margin: 8px 0;">{pr_number}</div>
                            <span style="display: inline-block; padding: 6px 16px; background-color: #dbeafe; color: #1e40af; border-radius: 20px; font-size: 14px; font-weight: 600; margin-top: 8px;">{status}</span>
                        </td>
                    </tr>
                    
                    <!-- Main Content -->
                    <tr>
                        <td style="padding: 30px 20px;">
                            <p style="color: #374151; font-size: 16px; line-height: 1.6; margin: 0 0 24px 0;">
                                A new Purchase Requisition has been created and requires your approval. Please review the details below:
                            </p>
                            
                            <!-- PR Details Table -->
                            <table role="presentation" style="width: 100%; border-collapse: collapse; margin: 24px 0; background-color: #f9fafb; border-radius: 8px; overflow: hidden;">
                                <tr>
                                    <td style="padding: 16px; border-bottom: 1px solid #e5e7eb;">
                                        <strong style="color: #1f2937; font-size: 14px;">Material</strong>
                                    </td>
                                    <td style="padding: 16px; border-bottom: 1px solid #e5e7eb;">
                                        <span style="color: #374151; font-size: 14px;">{material_name}</span>
                                    </td>
                                </tr>
                                <tr>
                                    <td style="padding: 16px; border-bottom: 1px solid #e5e7eb; background-color: #ffffff;">
                                        <strong style="color: #1f2937; font-size: 14px;">Material Code</strong>
                                    </td>
                                    <td style="padding: 16px; border-bottom: 1px solid #e5e7eb; background-color: #ffffff;">
                                        <code style="background-color: #f3f4f6; padding: 4px 8px; border-radius: 4px; font-family: monospace; font-size: 13px; color: #1f2937;">{material_code}</code>
                                    </td>
                                </tr>
                                <tr>
                                    <td style="padding: 16px; border-bottom: 1px solid #e5e7eb;">
                                        <strong style="color: #1f2937; font-size: 14px;">Quantity</strong>
                                    </td>
                                    <td style="padding: 16px; border-bottom: 1px solid #e5e7eb;">
                                        <span style="color: #374151; font-size: 14px;">{quantity} {unit_of_measure}</span>
                                    </td>
                                </tr>
                                <tr>
                                    <td style="padding: 16px; border-bottom: 1px solid #e5e7eb; background-color: #ffffff;">
                                        <strong style="color: #1f2937; font-size: 14px;">Unit Price</strong>
                                    </td>
                                    <td style="padding: 16px; border-bottom: 1px solid #e5e7eb; background-color: #ffffff;">
                                        <span style="color: #374151; font-size: 14px;">${unit_price:.2f}</span>
                                    </td>
                                </tr>
                                <tr>
                                    <td style="padding: 16px; border-bottom: 1px solid #e5e7eb;">
                                        <strong style="color: #1f2937; font-size: 14px;">Supplier</strong>
                                    </td>
                                    <td style="padding: 16px; border-bottom: 1px solid #e5e7eb;">
                                        <span style="color: #374151; font-size: 14px;">{supplier_name}</span>
                                    </td>
                                </tr>
                                <tr>
                                    <td style="padding: 16px; border-bottom: 1px solid #e5e7eb; background-color: #ffffff;">
                                        <strong style="color: #1f2937; font-size: 14px;">Requested By</strong>
                                    </td>
                                    <td style="padding: 16px; border-bottom: 1px solid #e5e7eb; background-color: #ffffff;">
                                        <span style="color: #374151; font-size: 14px;">{requested_by}</span>
                                    </td>
                                </tr>
                                <tr>
                                    <td style="padding: 16px; border-bottom: 1px solid #e5e7eb;">
                                        <strong style="color: #1f2937; font-size: 14px;">Requested At</strong>
                                    </td>
                                    <td style="padding: 16px; border-bottom: 1px solid #e5e7eb;">
                                        <span style="color: #374151; font-size: 14px;">{timestamp}</span>
                                    </td>
                                </tr>
                                <tr style="background-color: #ecfdf5;">
                                    <td style="padding: 16px;">
                                        <strong style="color: #065f46; font-size: 16px;">Total Estimated Cost</strong>
                                    </td>
                                    <td style="padding: 16px;">
                                        <span style="color: #059669; font-size: 24px; font-weight: bold;">${total_cost:.2f}</span>
                                    </td>
                                </tr>
                            </table>
                            
                            <!-- Call to Action -->
                            <div style="background-color: #eff6ff; border-left: 4px solid #2563eb; padding: 20px; border-radius: 8px; margin: 24px 0;">
                                <p style="color: #1e40af; margin: 0 0 12px 0; font-size: 16px; font-weight: 600;">Action Required</p>
                                <p style="color: #1e40af; margin: 0; font-size: 14px; line-height: 1.6;">
                                    Please review this Purchase Requisition and approve or reject it in your procurement system.
                                </p>
                            </div>
                        </td>
                    </tr>
                    
                    <!-- Footer -->
                    <tr>
                        <td style="padding: 20px; text-align: center; background-color: #f9fafb; border-top: 1px solid #e5e7eb; border-radius: 0 0 8px 8px;">
                            <p style="color: #6b7280; font-size: 12px; margin: 0;">
                                This is an automated notification from PR Agent System.<br>
                                Please do not reply to this email.
                            </p>
                        </td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>
</body>
</html>
"""
    return html


def create_approval_email_text(pr_details: Dict[str, Any]) -> str:
    """
    Create plain text email template for PR approval request (fallback).

    Args:
        pr_details: PR record dictionary with all details

    Returns:
        Plain text email body as string
    """
    pr_number = pr_details.get('PRNumber', 'N/A')
    material_name = pr_details.get('MaterialName', 'N/A')
    material_code = pr_details.get('MaterialCode', 'N/A')
    quantity = pr_details.get('Quantity', 0)
    unit_of_measure = pr_details.get('UnitOfMeasure', 'units')
    unit_price = pr_details.get('UnitPriceAtTime', 0.0)
    total_cost = pr_details.get('TotalEstimatedCost', 0.0)
    supplier_name = pr_details.get('SupplierName', 'Not specified')
    requested_by = pr_details.get('RequestedBy', 'Unknown')
    requested_at = pr_details.get('RequestedAt')
    status = pr_details.get('Status', 'Pending')

    # Format timestamp
    if requested_at:
        if isinstance(requested_at, datetime):
            timestamp = requested_at.strftime('%Y-%m-%d %H:%M:%S')
        else:
            timestamp = str(requested_at)
    else:
        timestamp = 'N/A'

    text = f"""
PR Agent - Purchase Requisition Approval Request
{'=' * 60}

PR Number: {pr_number}
Status: {status}

A new Purchase Requisition has been created and requires your approval.

PR Details:
-----------
Material: {material_name}
Material Code: {material_code}
Quantity: {quantity} {unit_of_measure}
Unit Price: ${unit_price:.2f}
Total Estimated Cost: ${total_cost:.2f}
Supplier: {supplier_name}
Requested By: {requested_by}
Requested At: {timestamp}

Action Required:
---------------
Please review this Purchase Requisition and approve or reject it in your procurement system.

{'=' * 60}
This is an automated notification from PR Agent System.
Please do not reply to this email.
"""
    return text.strip()

